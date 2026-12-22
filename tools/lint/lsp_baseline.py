"""Compares a luau-lsp analyze log with the known findings in luau-baseline.txt.

The codebase is untyped (non-strict), so luau-lsp reports a few thousand findings that are not bugs: cyclic requires,
fields that other modules add later (hooks), narrowing the checker cannot follow. They are recorded once in the baseline;
the check fails only on a finding that is NOT in it, so a new type error stands out. A finding is keyed by file, message
and the text of its source line (not the line number), so moving code does not make old findings look new.

    python3 lsp_baseline.py check  <log>...   # prints new findings, exit 1 if any
    python3 lsp_baseline.py update <log>...   # rewrites the baseline from the logs
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
BASELINE = os.path.join(HERE, "luau-baseline.txt")
LINE = re.compile(r"^(?P<file>\S+?)(?: \[[^\]]*\])?\((?P<line>\d+),(?P<col>\d+)\): (?P<kind>\w+): (?P<msg>.*)$")
# the cyclic-require notice lists the whole cycle (its order and its full paths change from run to run and machine to
# machine), and some notices name a line, which moves with every edit above it: neither is part of the key
CYCLE = re.compile(r"(Cyclic dependencies are only supported if all modules in the cycle use).*")
AT_LINE = re.compile(r"\bline \d+")

_lines = {}


def source_line(path, n):
    if path not in _lines:
        try:
            _lines[path] = open(path, encoding="utf-8", errors="replace").read().split("\n")
        except OSError:
            _lines[path] = []
    rows = _lines[path]
    return rows[n - 1].strip() if 0 < n <= len(rows) else ""


def findings(logs):
    out = {}
    for log in logs:
        for raw in open(log, encoding="utf-8", errors="replace"):
            m = LINE.match(raw.rstrip("\n"))
            if not m:
                continue
            path = m["file"]
            rel = os.path.relpath(path, ROOT) if os.path.isabs(path) else path
            rel = rel.replace("\\", "/")  # the baseline is written on Linux
            msg = AT_LINE.sub("line N", CYCLE.sub(r"\1", m["msg"]))
            key = "%s | %s: %s | %s" % (rel, m["kind"], msg, source_line(path if os.path.isabs(path) else os.path.join(ROOT, path), int(m["line"])))
            out.setdefault(key, "%s:%s: %s: %s" % (rel, m["line"], m["kind"], m["msg"][:300]))
    return out


def main():
    mode, logs = sys.argv[1], sys.argv[2:]
    found = findings(logs)
    if mode == "update":
        with open(BASELINE, "w") as f:
            f.write("# luau-lsp findings that are known and accepted (see lsp_baseline.py). Regenerate: tools/check.sh --update-baseline\n")
            for key in sorted(found):
                f.write(key + "\n")
        print("baseline: %d findings recorded" % len(found))
        return 0
    known = set()
    if os.path.exists(BASELINE):
        for l in open(BASELINE, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                head, _, src = l.rstrip("\n").rpartition(" | ")
                known.add(AT_LINE.sub("line N", CYCLE.sub(r"\1", head)) + " | " + src)
    new = sorted(k for k in found if k not in known)
    for k in new:
        print("NEW  " + found[k])
    print("types: %d findings, %d known, %d new" % (len(found), len(found) - len(new), len(new)))
    return 1 if new else 0


sys.exit(main())
