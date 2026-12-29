import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
def main():
    message = Path(sys.argv[1])
    source = sys.argv[2] if len(sys.argv) > 2 else ""
    existing = message.read_text(encoding="utf-8")
    if source in ("message", "merge", "squash", "commit") or any(
        line.strip() and not line.lstrip().startswith("#") for line in existing.splitlines()
    ):
        return
    diff = subprocess.check_output(["git", "diff", "--cached"], text=True)
    if not diff.strip():
        return
    payload = json.dumps({
        "model": "qwen2.5-coder:1.5b",
        "prompt": "Return one English Conventional Commit title, type(scope): description. Describe only this staged diff. No markdown.\n" + diff,
        "stream": False
    }).encode()
    request = urllib.request.Request("http://localhost:11434/api/generate", data=payload,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            title = json.load(response)["response"].strip()
        if not re.fullmatch(r"(feat|fix|docs|style|refactor|test|chore|build|ci|perf)(\([a-zA-Z0-9_-]+\))?: [A-Za-z0-9][ -~]{0,71}", title):
            raise ValueError("invalid title format")
        message.write_text(title + "\n" + existing, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Enter commit message manually:", error, file=sys.stderr)
if __name__ == "__main__":
    main()

