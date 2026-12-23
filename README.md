# gazeg

Small Python command that checks Python code for a consistent string quote style and can fix it.

gazeg - check python code for quote style, in Python

## Motivation

It is easy to assume this is solved. Python accepts single and double quotes alike, so codebases with several contributors drift into a mix of both. It does no harm at run time but causes noisy diffs and repeated review comments. Changing quotes with search and replace is risky: apostrophes inside strings, escape sequences, raw strings, docstrings and comments all get caught, and the result may not even parse. Large formatters solve it but also rewrite much else, which a team may not want in an established project. A narrow check that touches only quotes keeps the change easy to review.

## Running it

```sh
python3 quotelint.py sample.py
```

It takes Python files or folders and reports each wrongly quoted string by line and column, optionally rewriting them.

## What it catches

- Reports file, line, column and rule code for strings using the non-preferred quote character.
- Strings that would need extra escaping after switching quotes are left as they are.
- Files are changed only with the fix flag, preserving encoding and Windows line endings.
- Triple-quoted strings written with single quotes are flagged to use double quotes instead.

## Getting it

```sh
git clone https://github.com/gomyx/gazeg
```

Single file, standard library only. Works on Python 3.10 or newer.

## Flags

| Option | Effect |
|---|---|
| `--quote` | double (default) or single |
| `--fix` | rewrite files |

## Known gaps

- F-strings with placeholders are not checked, and on Python 3.12 or later no f-strings are.
- There are no inline ignore comments or config file.

## Helping out

If it mis-reports something, attach the input; that is all I need.

## Sample output

```
sample.py:2:8: Q001 use double quotes
sample.py:5:11: Q001 use double quotes
sample.py:7:9: Q002 triple-quoted string should use """
1 file(s) checked, 6 finding(s), 0 fixed
```

## Tests

The sample input is the fixture, with an expected report under tests/; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Flags only, no config file. Output is ordered and reproducible.

## Questions

**Why one file?**
So it can be vendored into a repo and reviewed in a few minutes.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**Does it work in pipelines?**
That is the main use. Check the exit code, or parse the output.

## History

- v0.1.0: initial release.

## Scope

gazeg only handles this one job. Anything outside that, such as converting formats or fixing unrelated problems, is left to other tools so the output stays small and predictable.
