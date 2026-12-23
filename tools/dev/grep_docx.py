#!/usr/bin/env python3
# =============================================================================
# grep_docx.py  -  Search inside .docx files (git grep cannot: they are zips)
# -----------------------------------------------------------------------------
# WHAT:  Strips the XML out of every .docx the repo tracks and counts the
#        matches of the patterns you pass (case-insensitive regexes).
# WHY:   The rebrand check ("git grep finds nothing") silently skipped
#        docs/game-design-doc.docx, which still carried the old names. The
#        patterns are arguments, not stored here, so the old names are not
#        written into a tracked file again.
# USAGE: python tools/dev/grep_docx.py PATTERN [PATTERN ...] [--ref REF]
#        Exit code 1 if anything matches, 0 if clean.
#        --ref REF  scan the files as of a git ref (e.g. origin/main)
#
# Written with help from Claude (Anthropic) via Claude Code.
# Made with ❤️ from your friendly hacker - er2oneousbit
# =============================================================================
import argparse
import io
import re
import subprocess
import sys
import zipfile


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args])


def docx_text(blob: bytes) -> str:
    """All text in a .docx (document, headers, footers, notes, properties)."""
    out = []
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in z.namelist():
            if name.endswith(".xml"):
                xml = z.read(name).decode("utf-8", "replace")
                out.append(re.sub(r"<[^>]+>", "", xml))
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Search inside tracked .docx files.")
    ap.add_argument("patterns", nargs="+", help="case-insensitive regexes")
    ap.add_argument("--ref", default="", help="git ref to scan (default: the working tree)")
    a = ap.parse_args()
    pats = [re.compile(p, re.I) for p in a.patterns]
    if a.ref:
        names = git("ls-tree", "-r", "--name-only", a.ref).decode().splitlines()
    else:
        names = git("ls-files").decode().splitlines()
    bad = 0
    for n in (x for x in names if x.lower().endswith(".docx")):
        blob = git("show", f"{a.ref}:{n}") if a.ref else open(n, "rb").read()
        text = docx_text(blob)
        for p in pats:
            hits = len(p.findall(text))
            if hits:
                print(f"{n}: {hits} match(es) for /{p.pattern}/")
                bad += hits
    print("clean" if not bad else f"{bad} match(es)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
