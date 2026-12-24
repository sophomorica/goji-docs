#!/usr/bin/env python3
"""Build a format 2 lesson: put the shared shell inside lesson.src.html, write index.html.

Usage: python3 build.py [--check] [<lesson.id> ...]   (no ids: every lesson with a lesson.src.html)
  --check  write nothing; exit 1 if an index.html is out of date
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LESSONS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "lessons")


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def build(lid):
    src, man = read(LESSONS, lid, "lesson.src.html"), json.loads(read(LESSONS, lid, "lesson.json"))
    facts = {k: man[k] for k in ("id", "version", "title")}
    parts = {
        "/*SHELL_CSS*/": read(HERE, "shell.css"),
        "/*SHELL_JS*/": read(HERE, "shell.js"),
        "/*LESSON*/{}": json.dumps(facts, ensure_ascii=False),
    }
    for mark, text in parts.items():
        if src.count(mark) != 1:
            sys.exit(f"{lid}: lesson.src.html needs {mark} exactly once")
        src = src.replace(mark, text)
    return src


def main():
    check = "--check" in sys.argv
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or sorted(
        d for d in os.listdir(LESSONS) if os.path.isfile(os.path.join(LESSONS, d, "lesson.src.html")))
    stale = 0
    for lid in ids:
        html, out = build(lid), os.path.join(LESSONS, lid, "index.html")
        if check:
            same = os.path.isfile(out) and read(out) == html
            stale += not same
            print(("OK    " if same else "STALE ") + lid)
        else:
            with open(out, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"built {lid} ({len(html.encode()) // 1024} KB)")
    sys.exit(1 if stale else 0)


if __name__ == "__main__":
    main()
