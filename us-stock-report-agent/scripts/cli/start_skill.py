from __future__ import annotations

from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import webbrowser


ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = ROOT / "reports"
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



def prompt(text: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{text}{suffix}: ").strip()
    return value or (default or "")



def choose_period() -> tuple[str | None, str | None, str | None]:
    print("\n请选择分析区间：")
    for idx, item in enumerate(PERIOD_OPTIONS, start=1):
        print(f"{idx}. {item}")
    while True:
        raw = input("输入编号: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(PERIOD_OPTIONS):
            selected = PERIOD_OPTIONS[int(raw) - 1]
            if selected == "自定义日期":
                start = prompt("开始日期，格式 YYYY-MM-DD")
                end = prompt("结束日期，格式 YYYY-MM-DD")
                return None, start, end
            return selected, None, None
        print("请输入有效编号。")



def latest_report_html() -> Path | None:
    if not REPORTS_DIR.exists():
        return None
    report_dirs = [p for p in REPORTS_DIR.iterdir() if p.is_dir() and (p / "report.html").exists()]
    if not report_dirs:
        return None
    report_dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return report_dirs[0] / "report.html"



def run_report() -> None:
    print("\n=== 生成美股报告 ===")
    query = prompt("输入股票代码或公司名", "NVDA")
    period, start, end = choose_period()
    forecast_choice = prompt("是否开启预测？输入 y 或 n", "y").lower()
    forecast_enabled = forecast_choice not in {"n", "no", "0"}

    cmd = [sys.executable, str(ROOT / "scripts" / "main.py"), query]
    if period:
        cmd.extend(["--period", period])
    else:
        cmd.extend(["--start", start or "", "--end", end or ""])
    cmd.append("--forecast" if forecast_enabled else "--no-forecast")

    print("\n即将执行：")
    print(" ".join(shlex.quote(part) for part in cmd))
    print()
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        print("\n[提示] 报告生成失败，请看上面的错误信息。\n")
        return

    latest = latest_report_html()
    if latest:
        print(f"\n最新报告：{latest}\n")
        open_now = prompt("是否立即打开最新 HTML 报告？输入 y 或 n", "y").lower()
        if open_now not in {"n", "no", "0"}:
            webbrowser.open(latest.resolve().as_uri())



def start_dashboard() -> None:
    url = "http://127.0.0.1:8765"
    print("\n正在启动可视化前端...\n")
    subprocess.Popen([sys.executable, str(ROOT / "scripts" / "frontend_server.py"), "--open-browser"], cwd=ROOT)
    print(f"前端地址：{url}")



def open_latest_report() -> None:
    latest = latest_report_html()
    if not latest:
        print("\n[提示] 还没有找到 report.html，请先生成一份报告。\n")
        return
    print(f"\n正在打开：{latest}\n")
    webbrowser.open(latest.resolve().as_uri())



def delete_all_reports() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    confirm = prompt("危险操作，确认删除所有报告？输入 yes 执行", "no").lower()
    if confirm != "yes":
        print("\n已取消，未删除任何报告。\n")
        return

    deleted_dirs = 0
    deleted_files = 0
    for path in REPORTS_DIR.iterdir():
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
            deleted_dirs += 1
        elif path.is_file():
            path.unlink(missing_ok=True)
            deleted_files += 1
    print(f"\n已删除全部报告，共清理 {deleted_dirs} 个报告目录，{deleted_files} 个零散文件。\n")



def main() -> int:
    while True:
        print("\n=== us-stock-report-agent 启动程序 ===")
        print("1. 生成新的股票分析报告")
        print("2. 启动可视化前端")
        print("3. 打开最新报告")
        print("4. 删除所有报告")
        print("0. 退出")
        choice = input("请选择: ").strip()
        if choice == "1":
            run_report()
        elif choice == "2":
            start_dashboard()
        elif choice == "3":
            open_latest_report()
        elif choice == "4":
            delete_all_reports()
        elif choice == "0":
            return 0
        else:
            print("请输入有效编号。")


if __name__ == "__main__":
    raise SystemExit(main())
