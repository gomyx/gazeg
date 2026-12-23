#!/usr/bin/env python3
"""gazeg: check that Python string literals use one quote style."""
import argparse
import io
import pathlib
import re
import sys
import tokenize

STRING = re.compile(r"""^([rRuUbBfFtT]*)('''|\"\"\"|'|")(.*)\2$""", re.S)


def check_literal(literal, preferred):
    """Return (code, message, replacement) for a badly quoted literal, else None."""
    m = STRING.match(literal)
    if not m:
        return None
    prefix, quote, body = m.groups()
    other = "'" if preferred == '"' else '"'
    if len(quote) == 3:
        # docstrings and triple-quoted text always use double quotes (PEP 257)
        if quote == '"""' or '"""' in body or body.endswith('"'):
            return None
        return "Q002", "triple-quoted string should use \"\"\"", f'{prefix}"""{body}"""'
    if quote != other or preferred in body:
        return None  # already right, or switching would need escapes
    fixed = body.replace("\\" + other, other) if "r" not in prefix.lower() else body
    name = "double" if preferred == '"' else "single"
    return "Q001", f"use {name} quotes", f"{prefix}{preferred}{fixed}{preferred}"


def scan(source, preferred):
    """Yield (row, col, code, message, start, end, replacement) for each finding."""
    depth = 0  # inside f-strings (3.12+) nested quotes are left alone
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        name = tokenize.tok_name[tok.type]
        if name in ("FSTRING_START", "TSTRING_START"):
            depth += 1
        elif name in ("FSTRING_END", "TSTRING_END"):
            depth -= 1
        elif name == "STRING" and depth == 0:
            if "f" in STRING.match(tok.string)[1].lower() and "{" in tok.string:
                continue
            found = check_literal(tok.string, preferred)
            if found:
                yield (*tok.start, found[0], found[1], tok.start, tok.end, found[2])


def apply_fixes(source, findings):
    starts = [0]
    for line in io.StringIO(source):
        starts.append(starts[-1] + len(line))
    for *_, start, end, new in reversed(findings):
        a, b = starts[start[0] - 1] + start[1], starts[end[0] - 1] + end[1]
        source = source[:a] + new + source[b:]
    return source


def python_files(paths):
    for raw in paths:
        path = pathlib.Path(raw)
        if path.is_dir():
            for found in sorted(path.rglob("*.py")):
                parts = found.relative_to(path).parts
                if not any(p.startswith(".") or p in ("venv", "node_modules", "__pycache__") for p in parts):
                    yield found
        else:
            yield path


def main():
    ap = argparse.ArgumentParser(prog="quotelint.py", description="Check Python code for quote style.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--quote", choices=["double", "single"], default="double")
    ap.add_argument("--fix", action="store_true", help="rewrite files (default only reports)")
    args = ap.parse_args()
    preferred = '"' if args.quote == "double" else "'"
    total = fixed = errors = files = 0
    for path in python_files(args.paths):
        try:
            data = path.read_bytes()
            encoding = tokenize.detect_encoding(io.BytesIO(data).readline)[0]
            source = data.decode(encoding)
            compile(source, str(path), "exec")
            findings = list(scan(source.replace("\r\n", "\n"), preferred))
        except (OSError, SyntaxError, ValueError, LookupError, tokenize.TokenError) as exc:
            print(f"{path}: cannot check: {exc}", file=sys.stderr)
            errors += 1
            continue
        files += 1
        total += len(findings)
        for row, col, code, message, *_ in findings:
            print(f"{path}:{row}:{col + 1}: {code} {message}")
        if args.fix and findings:
            result = apply_fixes(source.replace("\r\n", "\n"), findings)
            if "\r\n" in source:
                result = result.replace("\n", "\r\n")
            path.write_bytes(result.encode(encoding))
            fixed += len(findings)
    print(f"{files} file(s) checked, {total} finding(s), {fixed} fixed")
    if errors:
        return 2
    return 1 if total > fixed else 0


if __name__ == "__main__":
    sys.exit(main())
