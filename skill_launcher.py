from __future__ import annotations

from pathlib import Path
import re
import shlex
import subprocess
import sys
from typing import Any


ROOT = Path(__file__).resolve().parent
ENTRY_CANDIDATES = [
    Path("scripts/main.py"),
    Path("main.py"),
    Path("scripts/app.py"),
    Path("app.py"),
]



def parse_skill_meta(skill_dir: Path) -> dict[str, Any]:
    skill_file = skill_dir / "SKILL.md"
    text = skill_file.read_text(encoding="utf-8", errors="ignore")
    name_match = re.search(r"^name:\s*(.+)$", text, re.M)
    desc_match = re.search(r"^description:\s*(.+)$", text, re.M)
    return {
        "folder": skill_dir.name,
        "name": name_match.group(1).strip() if name_match else skill_dir.name,
        "description": desc_match.group(1).strip() if desc_match else "暂无描述",
        "path": skill_dir,
        "kind": "source",
    }



def parse_skill_package(skill_file: Path) -> dict[str, Any]:
    return {
        "folder": skill_file.stem,
        "name": skill_file.stem,
        "description": "已打包 .skill 文件，可分发或导入 OpenClaw。",
        "path": skill_file,
        "kind": "package",
    }



def list_skills() -> list[dict[str, Any]]:
    seen: set[str] = set()
    skills: list[dict[str, Any]] = []
    for path in sorted(ROOT.rglob("*")):
        if path.name == "__pycache__":
            continue
        if path.is_dir() and (path / "SKILL.md").exists():
            key = f"dir:{path.resolve()}"
            if key not in seen:
                skills.append(parse_skill_meta(path))
                seen.add(key)
        elif path.is_file() and path.suffix == ".skill":
            key = f"pkg:{path.resolve()}"
            if key not in seen:
                skills.append(parse_skill_package(path))
                seen.add(key)
    skills.sort(key=lambda item: (item["kind"], item["folder"].lower()))
    return skills



def detect_entry(skill_dir: Path) -> Path | None:
    for candidate in ENTRY_CANDIDATES:
        full = skill_dir / candidate
        if full.exists():
            return full
    return None



def find_matching_source(package_path: Path) -> Path | None:
    candidate = package_path.with_suffix("")
    if candidate.is_dir() and (candidate / "SKILL.md").exists():
        return candidate
    return None



def show_preview(file_path: Path, lines: int = 120) -> None:
    if not file_path.exists():
        print(f"\n[提示] 文件不存在: {file_path}\n")
        return
    print("\n" + "=" * 88)
    with file_path.open("r", encoding="utf-8", errors="ignore") as fh:
        for idx, line in enumerate(fh, start=1):
            if idx > lines:
                print("...（已截断）")
                break
            print(line.rstrip())
    print("=" * 88 + "\n")



def install_requirements(skill_dir: Path) -> None:
    req = skill_dir / "requirements.txt"
    if not req.exists():
        print("\n[提示] 这个 skill 没有 requirements.txt。\n")
        return
    cmd = [sys.executable, "-m", "pip", "install", "-r", str(req)]
    print("\n即将执行：")
    print(" ".join(shlex.quote(part) for part in cmd))
    subprocess.run(cmd, cwd=skill_dir)



def run_skill(skill_dir: Path) -> None:
    entry = detect_entry(skill_dir)
    if not entry:
        print("\n[提示] 没找到可直接运行的 main.py/app.py。你可以先看 run_app.md。\n")
        return

    raw_args = input("请输入要附加给 skill 的参数（可留空）: ").strip()
    extra_args = shlex.split(raw_args) if raw_args else []
    cmd = [sys.executable, str(entry), *extra_args]
    print("\n即将执行：")
    print(" ".join(shlex.quote(part) for part in cmd))
    print()
    subprocess.run(cmd, cwd=skill_dir)
    print()



def package_menu(skill: dict[str, Any]) -> None:
    package_path = skill["path"]
    while True:
        print(f"\n当前技能包: {skill['name']}  ({package_path})")
        print("1. 查看技能包路径")
        print("2. 查找同名源码目录")
        print("3. 使用说明")
        print("0. 返回上一级")
        choice = input("请选择: ").strip()
        if choice == "1":
            print(f"\n技能包路径: {package_path}\n")
        elif choice == "2":
            source_dir = find_matching_source(package_path)
            if source_dir:
                print(f"\n找到同名源码目录: {source_dir}\n")
            else:
                print("\n[提示] 没找到同名源码目录。这个条目是已打包 skill 文件，不是可直接执行的脚本工程。\n")
        elif choice == "3":
            print("\n[说明] .skill 文件适合分发或导入 OpenClaw，本启动器不能直接执行归档包。若要运行脚本，请进入对应源码目录。\n")
        elif choice == "0":
            return
        else:
            print("\n[提示] 请输入有效编号。\n")



def source_menu(skill: dict[str, Any]) -> None:
    skill_dir = skill["path"]
    while True:
        print(f"\n当前技能: {skill['name']}  ({skill_dir})")
        print("1. 查看 SKILL.md")
        print("2. 查看 run_app.md")
        print("3. 安装 requirements.txt")
        print("4. 启动这个 skill")
        print("5. 打开技能目录路径")
        print("0. 返回上一级")
        choice = input("请选择: ").strip()

        if choice == "1":
            show_preview(skill_dir / "SKILL.md")
        elif choice == "2":
            show_preview(skill_dir / "run_app.md")
        elif choice == "3":
            install_requirements(skill_dir)
        elif choice == "4":
            run_skill(skill_dir)
        elif choice == "5":
            print(f"\n技能目录: {skill_dir}\n")
        elif choice == "0":
            return
        else:
            print("\n[提示] 请输入有效编号。\n")



def skill_menu(skill: dict[str, Any]) -> None:
    if skill["kind"] == "package":
        package_menu(skill)
    else:
        source_menu(skill)



def main() -> int:
    while True:
        skills = list_skills()
        if not skills:
            print("没有扫描到任何 skill 源码目录或 .skill 包。")
            return 1

        print("\n=== FlyX Skills 启动器 ===")
        for idx, skill in enumerate(skills, start=1):
            desc = skill["description"]
            if len(desc) > 88:
                desc = desc[:85] + "..."
            tag = "源码" if skill["kind"] == "source" else "打包"
            print(f"{idx}. [{tag}] {skill['folder']}\n   {desc}")
        print("0. 退出")

        choice = input("\n请选择要进入的 skill: ").strip()
        if choice == "0":
            return 0
        if not choice.isdigit() or not (1 <= int(choice) <= len(skills)):
            print("\n[提示] 请输入有效编号。\n")
            continue
        skill_menu(skills[int(choice) - 1])


if __name__ == "__main__":
    raise SystemExit(main())
