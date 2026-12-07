"""Verify tests and the default CLI entry point for every project."""

import json
import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    projects = sorted(test.parent for test in root.glob("*/test_app.py"))
    if not projects:
        raise RuntimeError("no projects found")
    for project in projects:
        subprocess.run([sys.executable, "-B", "-m", "unittest", "-q"], cwd=project, check=True)
        output = subprocess.check_output([sys.executable, "-B", "app.py"], cwd=project, text=True)
        json.loads(output)
        print(f"{project.name}: tests and CLI passed", flush=True)
    print(f"{len(projects)} projects verified")


if __name__ == "__main__":
    main()
