#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


FEEDBACK_BLOCK_START = "<!-- FEEDBACK_LOCKED_RULES:START -->"
FEEDBACK_BLOCK_END = "<!-- FEEDBACK_LOCKED_RULES:END -->"
ACCEPTED_SYNTH_START = "<!-- SYNTHESIZED_ACCEPTED_RULES:START -->"
ACCEPTED_SYNTH_END = "<!-- SYNTHESIZED_ACCEPTED_RULES:END -->"
CANDIDATE_SYNTH_START = "<!-- SYNTHESIZED_CANDIDATE_RULES:START -->"
CANDIDATE_SYNTH_END = "<!-- SYNTHESIZED_CANDIDATE_RULES:END -->"

DEFAULT_STATE = {
    "version": 2,
    "created_at": None,
    "last_synthesized_at": None,
    "accepted_rule_count": 0,
    "candidate_rule_count": 0,
    "feedback_rule_count": 0,
    "patch_queue_count": 0,
}


@dataclass
class Config:
    target_skill_name: str
    target_skill_dir: Path
    evolution_dir: Path
    mode: str = "rules-first"
    allow_code_patches: bool = False
    require_repeated_signal: int = 2
    promote_user_feedback_immediately: bool = True
    auto_queue_doc_patches: bool = True
    config_path: Path | None = None


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_skill_name(skill_md: Path) -> str | None:
    if not skill_md.exists():
        return None
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:40]:
        if line.strip() == "---":
            break
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip()
    return None


def validate_scope(config_path: Path, target_skill_dir: Path, evolution_dir: Path, target_skill_name: str) -> None:
    target_skill_dir = target_skill_dir.resolve()
    evolution_dir = evolution_dir.resolve()
    config_dir = config_path.parent.resolve()

    if not target_skill_dir.exists():
        raise ValueError(f"target_skill_dir does not exist: {target_skill_dir}")
    if not config_dir.exists():
        raise ValueError(f"config directory does not exist: {config_dir}")
    if not is_within(config_dir, target_skill_dir):
        raise ValueError("config.json must live inside the bound target skill directory")
    if not is_within(evolution_dir, target_skill_dir):
        raise ValueError("evolution_dir must stay inside the bound target skill directory")

    skill_md = target_skill_dir / "SKILL.md"
    actual_name = parse_skill_name(skill_md)
    if actual_name is None:
        raise ValueError(f"unable to resolve target skill name from: {skill_md}")
    if actual_name != target_skill_name:
        raise ValueError(
            f"target_skill_name mismatch: config={target_skill_name!r}, SKILL.md={actual_name!r}"
        )



def load_config(path: Path) -> Config:
    raw = read_json(path)
    base = path.parent.resolve()
    target_skill_dir = (base / raw.get("target_skill_dir", "..")).resolve()
    evolution_dir = (base / raw.get("evolution_dir", "./evolution")).resolve()
    cfg = Config(
        target_skill_name=raw["target_skill_name"],
        target_skill_dir=target_skill_dir,
        evolution_dir=evolution_dir,
        mode=raw.get("mode", "rules-first"),
        allow_code_patches=bool(raw.get("allow_code_patches", False)),
        require_repeated_signal=max(1, int(raw.get("require_repeated_signal", 2))),
        promote_user_feedback_immediately=bool(raw.get("promote_user_feedback_immediately", True)),
        auto_queue_doc_patches=bool(raw.get("auto_queue_doc_patches", True)),
        config_path=path.resolve(),
    )
    validate_scope(cfg.config_path, cfg.target_skill_dir, cfg.evolution_dir, cfg.target_skill_name)
    return cfg



def accepted_template() -> str:
    return (
        "# Accepted Rules\n\n"
        "这些规则只服务 `wechat-video-growth-ops`，不属于 OpenClaw 全局记忆，也不能外溢到其他 skill。\n\n"
        "## Seeded Rules\n\n"
        "这些是人工预置的起始规则，默认长期保留，除非人工改写。\n\n"
        "- 暂无 seeded rules\n\n"
        "## Feedback-Locked Rules\n\n"
        "这些规则直接来自用户反馈，优先级高于旧经验，应立即生效。\n\n"
        f"{FEEDBACK_BLOCK_START}\n"
        "- 暂无 feedback-locked rules\n"
        f"{FEEDBACK_BLOCK_END}\n\n"
        "## Synthesized Rules\n\n"
        "这些规则来自重复 signal 的局部综合，只对当前 skill 生效。\n\n"
        f"{ACCEPTED_SYNTH_START}\n"
        "- 暂无 synthesized rules\n"
        f"{ACCEPTED_SYNTH_END}\n"
    )



def candidate_template() -> str:
    return (
        "# Candidate Rules\n\n"
        "这些规则尚未提升为 accepted，只能视为待验证经验。\n\n"
        f"{CANDIDATE_SYNTH_START}\n"
        "- 暂无 candidate rules\n"
        f"{CANDIDATE_SYNTH_END}\n"
    )



def ensure_layout(cfg: Config) -> None:
    cfg.evolution_dir.mkdir(parents=True, exist_ok=True)
    (cfg.evolution_dir / "snapshots").mkdir(parents=True, exist_ok=True)
    files = {
        "events.jsonl": "",
        "accepted_rules.md": accepted_template(),
        "candidate_rules.md": candidate_template(),
        "patch_queue.jsonl": "",
    }
    for name, initial in files.items():
        path = cfg.evolution_dir / name
        if not path.exists():
            path.write_text(initial, encoding="utf-8")

    state_path = cfg.evolution_dir / "state.json"
    if not state_path.exists():
        state = dict(DEFAULT_STATE)
        state["created_at"] = utc_now()
        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")



def read_state(cfg: Config) -> dict[str, Any]:
    ensure_layout(cfg)
    state = read_json(cfg.evolution_dir / "state.json")
    for key, value in DEFAULT_STATE.items():
        state.setdefault(key, value)
    return state



def write_state(cfg: Config, state: dict[str, Any]) -> None:
    (cfg.evolution_dir / "state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )



def append_jsonl(path: Path, obj: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + "\n")



def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    items: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return items



def snapshot_file(src: Path, snapshots_dir: Path) -> Path | None:
    if not src.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = snapshots_dir / f"{src.stem}-{stamp}{src.suffix}"
    shutil.copy2(src, dst)
    return dst



def normalize_lesson(text: str) -> str:
    return " ".join(text.strip().split())



def replace_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    if start_marker not in content or end_marker not in content:
        raise ValueError(f"missing markers: {start_marker} / {end_marker}")
    before, rest = content.split(start_marker, 1)
    _, after = rest.split(end_marker, 1)
    return before + start_marker + "\n" + body.rstrip() + "\n" + end_marker + after



def extract_block(content: str, start_marker: str, end_marker: str) -> str:
    if start_marker not in content or end_marker not in content:
        return ""
    _, rest = content.split(start_marker, 1)
    body, _ = rest.split(end_marker, 1)
    return body.strip()



def count_meaningful_rules(content: str) -> int:
    count = 0
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- "):
            continue
        if "暂无" in stripped:
            continue
        count += 1
    return count



def patch_queue_path(cfg: Config) -> Path:
    return cfg.evolution_dir / "patch_queue.jsonl"



def patch_queue_count(cfg: Config) -> int:
    return len(load_jsonl(patch_queue_path(cfg)))



def allowed_target_file(cfg: Config, target_file: str) -> Path:
    path = (cfg.target_skill_dir / target_file).resolve()
    if not is_within(path, cfg.target_skill_dir):
        raise ValueError("target_file must stay inside the bound target skill directory")
    return path



def upsert_feedback_rule(cfg: Config, lesson: str, target: str, summary: str) -> dict[str, Any]:
    accepted_path = cfg.evolution_dir / "accepted_rules.md"
    content = accepted_path.read_text(encoding="utf-8")
    current_block = extract_block(content, FEEDBACK_BLOCK_START, FEEDBACK_BLOCK_END)
    lines = [line.strip() for line in current_block.splitlines() if line.strip()]
    existing = [line for line in lines if "暂无" not in line]

    normalized_existing = {normalize_lesson(line[2:].split("（", 1)[0]): line for line in existing if line.startswith("- ")}
    key = normalize_lesson(lesson)
    new_line = f"- {lesson}  （source=user-feedback, target={target}, summary={summary}, time={utc_now()}）"
    normalized_existing[key] = new_line

    ordered = list(normalized_existing.values())
    body = "\n".join(ordered) if ordered else "- 暂无 feedback-locked rules"
    updated = replace_block(content, FEEDBACK_BLOCK_START, FEEDBACK_BLOCK_END, body)
    accepted_path.write_text(updated, encoding="utf-8")
    return {
        "accepted_rules_path": str(accepted_path),
        "feedback_rule_count": len(ordered),
    }



def queue_patch_if_needed(cfg: Config, summary: str, lesson: str, target: str, target_file: str | None) -> dict[str, Any] | None:
    if not cfg.auto_queue_doc_patches:
        return None
    if not target_file:
        return None
    allowed_path = allowed_target_file(cfg, target_file)
    entry = {
        "timestamp": utc_now(),
        "status": "queued",
        "source": "user-feedback",
        "summary": summary,
        "lesson": lesson,
        "target": target,
        "target_file": str(allowed_path),
        "recommended_action": "edit-smallest-relevant-local-file",
    }
    append_jsonl(patch_queue_path(cfg), entry)
    return entry



def refresh_state_counts(cfg: Config) -> dict[str, Any]:
    state = read_state(cfg)
    accepted_content = (cfg.evolution_dir / "accepted_rules.md").read_text(encoding="utf-8")
    candidate_content = (cfg.evolution_dir / "candidate_rules.md").read_text(encoding="utf-8")
    feedback_block = extract_block(accepted_content, FEEDBACK_BLOCK_START, FEEDBACK_BLOCK_END)
    state["accepted_rule_count"] = count_meaningful_rules(accepted_content)
    state["candidate_rule_count"] = count_meaningful_rules(candidate_content)
    state["feedback_rule_count"] = count_meaningful_rules(feedback_block)
    state["patch_queue_count"] = patch_queue_count(cfg)
    write_state(cfg, state)
    return state



def cmd_init(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    refresh_state_counts(cfg)
    print(json.dumps({
        "ok": True,
        "target_skill_name": cfg.target_skill_name,
        "target_skill_dir": str(cfg.target_skill_dir),
        "evolution_dir": str(cfg.evolution_dir),
        "mode": cfg.mode,
        "allow_code_patches": cfg.allow_code_patches,
        "promote_user_feedback_immediately": cfg.promote_user_feedback_immediately,
        "auto_queue_doc_patches": cfg.auto_queue_doc_patches,
    }, ensure_ascii=False, indent=2))
    return 0



def cmd_record(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    event = {
        "timestamp": utc_now(),
        "target_skill_name": cfg.target_skill_name,
        "event": args.event,
        "summary": args.summary,
        "lesson": normalize_lesson(args.lesson),
        "value": float(args.value),
        "tags": [tag.strip() for tag in args.tags.split(",") if tag.strip()],
    }
    append_jsonl(cfg.evolution_dir / "events.jsonl", event)
    state = refresh_state_counts(cfg)
    print(json.dumps({"ok": True, "recorded": event, "state": state}, ensure_ascii=False, indent=2))
    return 0



def cmd_feedback(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    lesson = normalize_lesson(args.lesson)
    event = {
        "timestamp": utc_now(),
        "target_skill_name": cfg.target_skill_name,
        "event": "correction",
        "summary": args.summary,
        "lesson": lesson,
        "value": float(args.value),
        "tags": ["user-feedback", args.target] + ([f"target-file:{args.target_file}"] if args.target_file else []),
    }
    append_jsonl(cfg.evolution_dir / "events.jsonl", event)

    feedback_result = None
    if cfg.promote_user_feedback_immediately:
        feedback_result = upsert_feedback_rule(cfg, lesson, args.target, args.summary)

    patch_entry = queue_patch_if_needed(cfg, args.summary, lesson, args.target, args.target_file)
    state = refresh_state_counts(cfg)
    print(json.dumps({
        "ok": True,
        "recorded": event,
        "feedback_promoted": feedback_result,
        "queued_patch": patch_entry,
        "state": state,
    }, ensure_ascii=False, indent=2))
    return 0



def cmd_synthesize(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    events = load_jsonl(cfg.evolution_dir / "events.jsonl")
    repeated_threshold = max(1, cfg.require_repeated_signal)

    lessons = []
    for event in events:
        tags = set(event.get("tags", []))
        if "user-feedback" in tags:
            continue
        lesson = normalize_lesson(event.get("lesson", ""))
        if lesson:
            lessons.append(lesson)

    counter = Counter(lessons)
    accepted = []
    candidate = []
    for lesson, count in counter.most_common():
        line = f"- {lesson}  （signals={count}）"
        if count >= repeated_threshold:
            accepted.append(line)
        else:
            candidate.append(line)

    accepted_path = cfg.evolution_dir / "accepted_rules.md"
    candidate_path = cfg.evolution_dir / "candidate_rules.md"
    snapshots_dir = cfg.evolution_dir / "snapshots"
    snapshot_file(accepted_path, snapshots_dir)
    snapshot_file(candidate_path, snapshots_dir)

    accepted_body = "\n".join(accepted) if accepted else "- 暂无 synthesized rules"
    candidate_body = "\n".join(candidate) if candidate else "- 暂无 candidate rules"

    accepted_content = accepted_path.read_text(encoding="utf-8")
    candidate_content = candidate_path.read_text(encoding="utf-8")
    accepted_content = replace_block(accepted_content, ACCEPTED_SYNTH_START, ACCEPTED_SYNTH_END, accepted_body)
    candidate_content = replace_block(candidate_content, CANDIDATE_SYNTH_START, CANDIDATE_SYNTH_END, candidate_body)

    accepted_path.write_text(accepted_content, encoding="utf-8")
    candidate_path.write_text(candidate_content, encoding="utf-8")

    state = refresh_state_counts(cfg)
    state["last_synthesized_at"] = utc_now()
    write_state(cfg, state)

    print(json.dumps({
        "ok": True,
        "accepted_rule_count": state["accepted_rule_count"],
        "candidate_rule_count": state["candidate_rule_count"],
        "feedback_rule_count": state["feedback_rule_count"],
        "accepted_rules_path": str(accepted_path),
        "candidate_rules_path": str(candidate_path),
    }, ensure_ascii=False, indent=2))
    return 0



def cmd_show_rules(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    sys.stdout.write((cfg.evolution_dir / "accepted_rules.md").read_text(encoding="utf-8"))
    return 0



def cmd_stats(args: argparse.Namespace) -> int:
    cfg = load_config(Path(args.config))
    ensure_layout(cfg)
    events = load_jsonl(cfg.evolution_dir / "events.jsonl")
    by_type = Counter(event.get("event", "unknown") for event in events)
    state = refresh_state_counts(cfg)
    accepted_path = cfg.evolution_dir / "accepted_rules.md"
    candidate_path = cfg.evolution_dir / "candidate_rules.md"

    print(json.dumps({
        "ok": True,
        "target_skill_name": cfg.target_skill_name,
        "event_count": len(events),
        "events_by_type": dict(by_type),
        "state": state,
        "paths": {
            "events": str(cfg.evolution_dir / "events.jsonl"),
            "accepted_rules": str(accepted_path),
            "candidate_rules": str(candidate_path),
            "patch_queue": str(patch_queue_path(cfg)),
        },
    }, ensure_ascii=False, indent=2))
    return 0



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Single-skill evolver for wechat-video-growth-ops")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for name in ["init", "synthesize", "show-rules", "stats"]:
        sub_parser = sub.add_parser(name)
        sub_parser.add_argument("--config", required=True)

    record = sub.add_parser("record")
    record.add_argument("--config", required=True)
    record.add_argument("--event", required=True, choices=["success", "failure", "correction", "pattern"])
    record.add_argument("--summary", required=True)
    record.add_argument("--lesson", required=True)
    record.add_argument("--value", default="0.0")
    record.add_argument("--tags", default="")

    feedback = sub.add_parser("feedback")
    feedback.add_argument("--config", required=True)
    feedback.add_argument("--summary", required=True)
    feedback.add_argument("--lesson", required=True)
    feedback.add_argument("--target", default="skill-behavior")
    feedback.add_argument("--target-file", default="")
    feedback.add_argument("--value", default="1.0")
    return parser


COMMANDS = {
    "init": cmd_init,
    "record": cmd_record,
    "feedback": cmd_feedback,
    "synthesize": cmd_synthesize,
    "show-rules": cmd_show_rules,
    "stats": cmd_stats,
}



def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return COMMANDS[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
