"""Проверка тестов и сохранённых результатов без вызовов внешних API."""
import os
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def results():
    traces = ROOT / "experiments/traces_sanitized.jsonl"
    data = list(map(json.loads, traces.read_text("utf8").splitlines()))
    for mode in ("demo", "two", "six"):
        group = [r for r in data if r["mode"] == mode]
        ok = sum(r["success"] for r in group)
        print(mode, "решено", ok, "из", len(group))
    case = next(r for r in data if r["mode"] == "six" and r["id"] == "T1")
    for step in case["trace"]:
        print(step["round"], step["name"], step["args"])
    print("Статус:", case["status"], "Раундов:", case["rounds"])


def check():
    run = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT, capture_output=True, encoding="utf8", errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    print(run.stderr.strip())
    run.check_returncode()
    print("\nПроверка по сохранённым файлам")
    results()


def save_report(number):
    import contextlib
    import io
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        print(f"ЛР {number}  |  python main.py --check")
        check()
    print(output.getvalue(), end="")
    (ROOT / f"LLM{number}_check.txt").write_text(output.getvalue(), encoding="utf8")
