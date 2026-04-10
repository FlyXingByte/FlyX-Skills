from __future__ import annotations

import argparse
from datetime import datetime
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import parse_qs, unquote
import webbrowser
import os


ROOT = Path(__file__).resolve().parent.parent.parent
REPORTS_DIR = ROOT / "reports"
MAIN_SCRIPT = ROOT / "scripts" / "main.py"
PERIOD_OPTIONS = [
    "当天",
    "本周",
    "最近5个交易日",
    "最近1个月",
    "最近3个月",
    "最近6个月",
    "最近1年",
    "自定义日期",
]
DEFAULT_FORM = {
    "query": "NVDA",
    "period": "最近3个月",
    "start": "",
    "end": "",
    "forecast": "on",
}



def discover_reports() -> list[dict[str, str]]:
    reports: list[dict[str, str]] = []
    if not REPORTS_DIR.exists():
        return reports

    folders = [p for p in REPORTS_DIR.iterdir() if p.is_dir()]
    for folder in sorted(folders, key=lambda p: p.stat().st_mtime, reverse=True):
        report_html = folder / "report.html"
        summary_md = folder / "summary.md"
        report_json = folder / "report_data.json"
        price_csv = folder / "price_history.csv"
        reports.append(
            {
                "name": folder.name,
                "updated": datetime.fromtimestamp(folder.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                "html": f"/{folder.name}/report.html" if report_html.exists() else "",
                "summary": f"/{folder.name}/summary.md" if summary_md.exists() else "",
                "json": f"/{folder.name}/report_data.json" if report_json.exists() else "",
                "csv": f"/{folder.name}/price_history.csv" if price_csv.exists() else "",
            }
        )
    return reports



def latest_report() -> dict[str, str] | None:
    reports = discover_reports()
    return reports[0] if reports else None



def delete_all_reports() -> tuple[int, int]:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    deleted_dirs = 0
    deleted_files = 0
    for path in REPORTS_DIR.iterdir():
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
            deleted_dirs += 1
        elif path.is_file():
            path.unlink(missing_ok=True)
            deleted_files += 1
    return deleted_dirs, deleted_files



def _badge_class(level: str) -> str:
    return {
        "success": "banner success",
        "error": "banner error",
        "info": "banner info",
    }.get(level, "banner info")



def _render_report_cards(reports: list[dict[str, str]]) -> str:
    cards = []
    for item in reports[:12]:
        links = []
        if item["html"]:
            links.append(f'<a class="primary" href="{escape(item["html"])}">打开报告</a>')
        if item["summary"]:
            links.append(f'<a href="{escape(item["summary"])}">摘要</a>')
        if item["json"]:
            links.append(f'<a href="{escape(item["json"])}">JSON</a>')
        if item["csv"]:
            links.append(f'<a href="{escape(item["csv"])}">CSV</a>')
        cards.append(
            f"""
            <div class="report-card">
              <div class="report-name">{escape(item['name'])}</div>
              <div class="report-time">更新时间：{escape(item['updated'])}</div>
              <div class="report-links">{' '.join(links) if links else '<span class="muted">没有可打开文件</span>'}</div>
            </div>
            """.strip()
        )
    return "".join(cards) if cards else '<div class="empty-block">还没有报告，先在左侧表单里生成一份。</div>'



def build_index_html(
    *,
    message: str = "",
    level: str = "info",
    details: str = "",
    form_data: dict[str, str] | None = None,
) -> bytes:
    reports = discover_reports()
    latest = latest_report()
    form = {**DEFAULT_FORM, **(form_data or {})}
    period_options = []
    for item in PERIOD_OPTIONS:
        selected = "selected" if form.get("period") == item else ""
        period_options.append(f'<option value="{escape(item)}" {selected}>{escape(item)}</option>')

    latest_block = ""
    if latest and latest.get("html"):
        latest_block = f"""
        <div class="latest-card">
          <div class="latest-label">最新报告</div>
          <div class="latest-name">{escape(latest['name'])}</div>
          <div class="latest-actions">
            <a class="btn primary" href="{escape(latest['html'])}">打开 HTML</a>
            <a class="btn" href="{escape(latest['summary'])}">查看摘要</a>
          </div>
        </div>
        """

    banner = ""
    if message:
        details_block = f'<pre class="log-box">{escape(details)}</pre>' if details else ""
        banner = f'<div class="{_badge_class(level)}"><div>{escape(message)}</div>{details_block}</div>'

    html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>us-stock-report-agent 可视化前端</title>
  <style>
    :root {{
      --bg: #f4f7fb;
      --card: #ffffff;
      --text: #111827;
      --muted: #667085;
      --border: #e5e7eb;
      --accent: #2563eb;
      --accent-soft: #e8f0ff;
      --success: #16a34a;
      --success-soft: #edfdf3;
      --error: #dc2626;
      --error-soft: #fef2f2;
      --info-soft: #eff6ff;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; background: var(--bg); color: var(--text); }}
    .wrap {{ max-width: 1420px; margin: 0 auto; padding: 18px; }}
    .hero {{ display: grid; grid-template-columns: 420px 1fr; gap: 18px; align-items: start; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 20px; box-shadow: 0 14px 34px rgba(15, 23, 42, 0.05); }}
    .panel {{ padding: 20px; }}
    .tag {{ display: inline-block; padding: 6px 10px; background: var(--accent-soft); color: var(--accent); border-radius: 999px; font-size: 12px; font-weight: 700; }}
    h1 {{ margin: 10px 0 8px; font-size: 30px; }}
    .sub {{ color: var(--muted); line-height: 1.7; }}
    .banner {{ margin: 0 0 16px; padding: 14px 16px; border-radius: 16px; border: 1px solid var(--border); }}
    .banner.success {{ background: var(--success-soft); border-color: #bbf7d0; color: #166534; }}
    .banner.error {{ background: var(--error-soft); border-color: #fecaca; color: #991b1b; }}
    .banner.info {{ background: var(--info-soft); border-color: #bfdbfe; color: #1d4ed8; }}
    .log-box {{ margin-top: 10px; padding: 12px; background: rgba(255,255,255,0.75); border-radius: 12px; white-space: pre-wrap; font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 12px; color: #334155; max-height: 240px; overflow: auto; }}
    .form-grid {{ display: grid; gap: 14px; }}
    label {{ display: block; font-size: 13px; font-weight: 700; margin-bottom: 6px; color: #374151; }}
    input[type="text"], input[type="date"], select {{ width: 100%; border: 1px solid var(--border); border-radius: 12px; padding: 12px 14px; font-size: 14px; background: #fff; }}
    .row-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    .checkbox {{ display: flex; align-items: center; gap: 10px; padding: 12px 14px; border: 1px solid var(--border); border-radius: 12px; background: #fafcff; }}
    .actions {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 4px; }}
    .btn, button {{ display: inline-flex; align-items: center; justify-content: center; padding: 12px 16px; border-radius: 12px; border: 1px solid var(--border); background: white; color: var(--text); text-decoration: none; font-weight: 700; cursor: pointer; }}
    .btn.primary, button.primary {{ background: var(--accent); color: white; border-color: var(--accent); }}
    .btn.danger, button.danger {{ background: #fff1f2; color: #b42318; border-color: #fecdd3; }}
    .board {{ display: grid; gap: 18px; }}
    .stats {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }}
    .stat {{ padding: 16px; border-radius: 16px; background: #fbfcff; border: 1px solid var(--border); }}
    .stat-label {{ color: var(--muted); font-size: 12px; }}
    .stat-value {{ margin-top: 8px; font-size: 22px; font-weight: 800; }}
    .latest-card {{ padding: 18px; border-radius: 18px; background: linear-gradient(135deg, #ffffff, #eef4ff); border: 1px solid var(--border); }}
    .latest-label {{ color: var(--muted); font-size: 12px; }}
    .latest-name {{ margin-top: 8px; font-size: 22px; font-weight: 800; }}
    .latest-actions {{ margin-top: 12px; display: flex; gap: 10px; flex-wrap: wrap; }}
    .section-title {{ font-size: 22px; font-weight: 800; margin-bottom: 12px; }}
    .report-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
    .report-card {{ padding: 16px; border-radius: 16px; border: 1px solid var(--border); background: #fbfcff; }}
    .report-name {{ font-size: 17px; font-weight: 700; }}
    .report-time {{ color: var(--muted); font-size: 12px; margin-top: 6px; }}
    .report-links {{ margin-top: 10px; display: flex; gap: 8px; flex-wrap: wrap; }}
    .report-links a {{ padding: 8px 12px; border-radius: 10px; background: #eef2ff; color: #1d4ed8; text-decoration: none; }}
    .report-links a.primary {{ background: #dbeafe; color: #1e40af; font-weight: 700; }}
    .muted {{ color: var(--muted); }}
    .hint {{ color: var(--muted); font-size: 13px; line-height: 1.7; margin-top: 6px; }}
    .empty-block {{ padding: 18px; border-radius: 16px; border: 1px dashed var(--border); color: var(--muted); background: #fff; }}
    @media (max-width: 1080px) {{
      .hero {{ grid-template-columns: 1fr; }}
      .stats, .report-grid {{ grid-template-columns: 1fr 1fr; }}
    }}
    @media (max-width: 720px) {{
      .stats, .report-grid, .row-2 {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 26px; }}
      .wrap {{ padding: 12px; }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <section class="card panel">
        <span class="tag">交互式前端启动页</span>
        <h1>us-stock-report-agent</h1>
        <div class="sub">在这个页面里直接输入股票代码或公司名，选择区间与预测开关，点一下就生成中文交互式报告。</div>
        <div class="hint">支持示例：AAPL、TSLA、NVDA、MSFT、Apple、Tesla、Nvidia、Microsoft</div>
        <form class="form-grid" method="post" action="/generate" style="margin-top:16px;">
          <div>
            <label for="query">股票代码或公司名</label>
            <input id="query" name="query" type="text" value="{escape(form['query'])}" placeholder="例如 NVDA 或 Nvidia" required />
          </div>
          <div>
            <label for="period">分析区间</label>
            <select id="period" name="period" onchange="toggleCustomDates()">{''.join(period_options)}</select>
          </div>
          <div id="custom-dates" class="row-2">
            <div>
              <label for="start">开始日期</label>
              <input id="start" name="start" type="date" value="{escape(form['start'])}" />
            </div>
            <div>
              <label for="end">结束日期</label>
              <input id="end" name="end" type="date" value="{escape(form['end'])}" />
            </div>
          </div>
          <label class="checkbox"><input type="checkbox" name="forecast" {'checked' if form.get('forecast') == 'on' else ''} /> 启用短期情景观察（谨慎标注，非投资建议）</label>
          <div class="actions">
            <button class="primary" type="submit">生成报告</button>
            <a class="btn" href="/">刷新列表</a>
          </div>
        </form>
        <form method="post" action="/delete-all" onsubmit="return confirmDeleteAll()" style="margin-top:12px;">
          <input type="hidden" name="confirm" value="yes" />
          <button class="danger" type="submit">一键删除所有报告</button>
        </form>
        <div class="hint">危险操作，会清空 reports 目录下的全部报告文件。</div>
      </section>

      <section class="board">
        {banner}
        <section class="card panel">
          <div class="section-title">快速入口</div>
          <div class="stats">
            <div class="stat"><div class="stat-label">报告总数</div><div class="stat-value">{len(reports)}</div></div>
            <div class="stat"><div class="stat-label">默认地址</div><div class="stat-value" style="font-size:18px;">127.0.0.1:8765</div></div>
            <div class="stat"><div class="stat-label">当前模式</div><div class="stat-value" style="font-size:18px;">简洁看板 + 交互生成</div></div>
          </div>
          <div style="margin-top:14px;">{latest_block or '<div class="empty-block">还没有最新报告，先生成一份即可。</div>'}</div>
        </section>

        <section class="card panel">
          <div class="section-title">最近报告</div>
          <div class="report-grid">{_render_report_cards(reports)}</div>
        </section>
      </section>
    </div>
  </div>

  <script>
    function toggleCustomDates() {{
      const period = document.getElementById('period').value;
      const box = document.getElementById('custom-dates');
      box.style.display = period === '自定义日期' ? 'grid' : 'none';
    }}
    function confirmDeleteAll() {{
      return window.confirm('确认删除所有报告吗？这个操作会清空 reports 目录，且无法恢复。');
    }}
    toggleCustomDates();
  </script>
</body>
</html>
    """
    return html.encode("utf-8")



def run_generation(form: dict[str, str]) -> tuple[bool, str, str, dict[str, str]]:
    query = (form.get("query") or "").strip()
    period = (form.get("period") or "最近3个月").strip()
    start = (form.get("start") or "").strip()
    end = (form.get("end") or "").strip()
    forecast_enabled = form.get("forecast") == "on"

    if not query:
        return False, "请输入股票代码或公司名。", "", form
    if period == "自定义日期" and (not start or not end):
        return False, "自定义日期模式下，请同时填写开始日期和结束日期。", "", form

    cmd = [sys.executable, str(MAIN_SCRIPT), query]
    if period == "自定义日期":
        cmd.extend(["--start", start, "--end", end])
    else:
        cmd.extend(["--period", period])
    cmd.append("--forecast" if forecast_enabled else "--no-forecast")

    env = os.environ.copy()
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")
    completed = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    output = (completed.stdout or "").strip()
    error = (completed.stderr or "").strip()
    details = output if completed.returncode == 0 else "\n\n".join(part for part in [output, error] if part).strip()

    if completed.returncode != 0:
        if "ModuleNotFoundError" in details or "No module named" in details:
            return (
                False,
                "当前 Python 环境缺少依赖。请关闭当前窗口后，用 start.bat 或 start_skill.bat 重新启动，它们会自动补装依赖。",
                details,
                form,
            )
        return False, "报告生成失败，请检查输入或下方日志。", details, form

    latest = latest_report()
    latest_name = latest["name"] if latest else "最新报告"
    success_message = f"报告生成成功，已刷新列表。你现在可以直接打开 {latest_name}。"
    refreshed_form = {**form, "query": query, "period": period, "start": start, "end": end, "forecast": "on" if forecast_enabled else ""}
    return True, success_message, details, refreshed_form


class ReportHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory: str | None = None, **kwargs):
        super().__init__(*args, directory=str(REPORTS_DIR), **kwargs)

    def _send_html(self, payload: bytes) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = unquote(self.path)
        if path in {"/", "/index.html"}:
            self._send_html(build_index_html())
            return
        return super().do_GET()

    def do_POST(self):
        path = unquote(self.path)
        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length).decode("utf-8", errors="ignore")
        parsed = {key: values[0] if values else "" for key, values in parse_qs(raw).items()}

        if path == "/generate":
            if "forecast" in raw and "forecast" not in parsed:
                parsed["forecast"] = "on"
            ok, message, details, refreshed_form = run_generation(parsed)
            payload = build_index_html(
                message=message,
                level="success" if ok else "error",
                details=details,
                form_data=refreshed_form,
            )
            self._send_html(payload)
            return

        if path == "/delete-all":
            if parsed.get("confirm") != "yes":
                payload = build_index_html(message="删除操作未确认，未执行。", level="info")
                self._send_html(payload)
                return
            deleted_dirs, deleted_files = delete_all_reports()
            payload = build_index_html(
                message=f"已删除全部报告，共清理 {deleted_dirs} 个报告目录，{deleted_files} 个零散文件。",
                level="success",
                details="reports 目录已清空。",
            )
            self._send_html(payload)
            return

        self.send_error(404, "Not Found")



def main() -> int:
    parser = argparse.ArgumentParser(description="启动 us-stock-report-agent 的可视化本地前端")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open-browser", action="store_true")
    args = parser.parse_args()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((args.host, args.port), ReportHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"可视化前端已启动: {url}")
    print(f"报告目录: {REPORTS_DIR}")
    print("按 Ctrl+C 停止。")
    if args.open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n前端已停止。")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
