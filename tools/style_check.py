#!/usr/bin/env python3
"""Mechanical code-comment style gate (rules in docs/conventions.md).

Scans .py/.sh/.js/.mjs files for: missing module description, dated audit or
leftover work-in-progress markers, commented-out code blocks, personal paths, and non-English
(Turkish-character) comments or docstrings. User-facing string literals are
never inspected. Exemptions live in tools/style-exempt.txt (glob|reason, or glob|tr-doc,tr-comment|reason).
Exit codes: 0 clean, 1 violations, 2 usage error.
"""
import ast
import fnmatch
import io
import os
import re
import sys
import tokenize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXEMPT_FILE = os.path.join(ROOT, "tools", "style-exempt.txt")
EXTENSIONS = (".py", ".sh", ".js", ".mjs")
SKIP_DIRS = {".git", "dist", "node_modules", "__pycache__", ".pytest_cache"}

# Consecutive code-looking comment lines that count as a commented-out block.
COMMENTED_CODE_MIN = 3

TURKISH = re.compile("[çğıöşüİÇĞÖŞÜ]")
MARKER = re.compile(
    r"\b(TODO|HACK|FIXME|XXX)\b"
    r"|\b(denetim|audit|oturum|session)\b[^\n]{0,24}\b20\d\d"
    r"|(?<![\w&/])#\d{1,3}\b",
    re.IGNORECASE,
)
PERSONAL_PATH = re.compile(r"/Us" r"ers/(?!you\b|name\b|user\b|<)[A-Za-z0-9_.-]+|/home/(?!you\b|user\b|<)[A-Za-z0-9_.-]+|[A-Za-z]:\\Users\\")
SH_CODE_START = re.compile(
    r"^(const|let|var|function|import|export|return|if|for|while|echo|cd|git|python3?|sh|rm|mkdir|cp|mv|cat|export|[A-Za-z_]\w*=)\b"
)


def load_exempt(path=EXEMPT_FILE):
    """Return a list of (glob, reason); a missing file means no exemptions."""
    out = []
    if not os.path.isfile(path):
        return out
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [x.strip() for x in line.split("|")]
        if len(parts) == 2:  # glob|reason: whole file
            parts.insert(1, "*")
        out.append((parts[0], parts[1], parts[2] if len(parts) > 2 else ""))
    return out


def is_exempt(rel, exempt):
    return any(fnmatch.fnmatch(rel, g) and rules == "*" for g, rules, _ in exempt)


def exempt_rules(rel, exempt):
    """Rules (tr-doc, tr-comment) waived for this file; '*' entries are handled by is_exempt."""
    out = set()
    for g, rules, _ in exempt:
        if fnmatch.fnmatch(rel, g) and rules != "*":
            out.update(r.strip() for r in rules.split(","))
    return out


def _py_comments_and_docs(text):
    """Yield (lineno, kind, body) for each # comment and docstring in Python source."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        tree = None
    if tree is not None:
        nodes = [tree] + [n for n in ast.walk(tree)
                          if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        for n in nodes:
            doc = ast.get_docstring(n, clean=False)
            if doc is not None:
                line = n.body[0].lineno if n.body else 1
                yield line, "doc", doc
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                body = tok.string.lstrip("#").strip()
                if tok.start[0] == 1 and tok.string.startswith("#!"):
                    continue
                if re.match(r"-\*-.*coding.*-\*-|coding[:=]", body):
                    continue
                yield tok.start[0], "comment", body
    except (tokenize.TokenError, IndentationError):
        pass


def _has_py_module_description(text):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return False
    if ast.get_docstring(tree):
        return True
    head = [l for l in text.splitlines()[:6] if l.strip()]
    return any(l.lstrip().startswith("#") and not l.startswith("#!") and len(l.strip("# ")) > 3 for l in head)


def _shlike_comments(text, js):
    """Yield (lineno, body) for full-line comments of sh or js source."""
    in_block = False
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if js:
            if in_block:
                yield i, s.strip("*/ ").strip()
                if "*/" in s:
                    in_block = False
                continue
            if s.startswith("//"):
                yield i, s[2:].strip()
            elif s.startswith("/*"):
                yield i, s[2:].strip("*/ ").strip()
                if "*/" not in s:
                    in_block = True
        else:
            if s.startswith("#") and not s.startswith("#!"):
                yield i, s.lstrip("#").strip()


def _has_other_module_description(text, js):
    lines = text.splitlines()
    for l in lines[:8]:
        s = l.strip()
        if not s or s.startswith("#!") or s in ('"use strict";', "'use strict';"):
            continue
        if js:
            return s.startswith(("//", "/*")) and len(s.strip("/* ")) > 3
        return s.startswith("#") and len(s.strip("# ")) > 3
    return False


def _looks_like_code(body, ext):
    if not body:
        return False
    if ext == ".py":
        try:
            ast.parse(body)
        except SyntaxError:
            return False
        return bool(re.search(r"[=(\[]|^(import|from|return|def|class|print|pass|raise)\b|:$", body))
    if body.endswith((";", "{", "}")):
        return True
    return bool(SH_CODE_START.match(body)) and bool(re.search(r"[$=()|<>]", body))


def check_file(path, rel=None, waived=()):
    """Return a list of 'rel:line: message' strings for one file."""
    rel = rel or os.path.relpath(path, ROOT).replace(os.sep, "/")
    ext = os.path.splitext(path)[1]
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        return ["%s:1: unreadable (%s)" % (rel, e)]
    if not text.strip():
        return []
    problems = []
    items = []  # (lineno, kind, body)
    if ext == ".py":
        if not _has_py_module_description(text):
            problems.append("%s:1: missing module description" % rel)
        items = list(_py_comments_and_docs(text))
    else:
        js = ext in (".js", ".mjs")
        if not _has_other_module_description(text, js):
            problems.append("%s:1: missing module description" % rel)
        items = [(i, "comment", b) for i, b in _shlike_comments(text, js)]
    for lineno, kind, body in items:
        if TURKISH.search(body) and ("tr-" + kind) not in waived:
            problems.append("%s:%d: non-English %s (Turkish characters)" % (rel, lineno, kind))
        if MARKER.search(body):
            problems.append("%s:%d: dated/session marker or TODO-style tag in %s" % (rel, lineno, kind))
    run = 0
    first = 0
    prev = -10
    for lineno, kind, body in items:
        if kind != "comment" or not _looks_like_code(body, ext):
            run = 0
            continue
        run = run + 1 if lineno == prev + 1 and run else 1
        if run == 1:
            first = lineno
        prev = lineno
        if run == COMMENTED_CODE_MIN:
            problems.append("%s:%d: commented-out code block (%d+ lines)" % (rel, first, COMMENTED_CODE_MIN))
    for i, line in enumerate(text.splitlines(), 1):
        if PERSONAL_PATH.search(line):
            problems.append("%s:%d: personal path" % (rel, i))
    return problems


def iter_files(root=ROOT):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for f in sorted(filenames):
            if f.endswith(EXTENSIONS):
                yield os.path.join(dirpath, f)


def main(argv):
    if len(argv) > 1 and argv[1] not in ("--list",):
        print("usage: style_check.py [--list]")
        return 2
    exempt = load_exempt()
    problems = []
    scanned = 0
    for path in iter_files():
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        if is_exempt(rel, exempt):
            continue
        scanned += 1
        problems.extend(check_file(path, rel, exempt_rules(rel, exempt)))
    for p in problems:
        print(p)
    print("style_check: %d files scanned, %d violations" % (scanned, len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
