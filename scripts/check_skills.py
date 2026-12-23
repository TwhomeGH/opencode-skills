# /// script
# dependencies = ["PyYAML"]
# ///
"""Read-only checks for this repository's skill layout and README index."""

import argparse
from collections import Counter
from pathlib import Path
import re
import sys
from urllib.parse import unquote

try:
    import yaml
except ImportError:
    print("Missing PyYAML. Use uv run scripts/check_skills.py or install PyYAML.", file=sys.stderr)
    sys.exit(2)


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate keys instead of silently keeping the last trigger."""

    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise yaml.YAMLError("duplicate key")
        return result


def metadata(text, folder):
    """Return the body offset and any frontmatter errors."""
    match = re.match(r"---[ \t]*\n(.*?)^---[ \t]*(?:\n|$)", text, re.M | re.S)
    if not match:
        return 0, ["missing YAML frontmatter"]
    offset = len(match.group().splitlines())
    try:
        data = yaml.load(match[1], Loader=UniqueLoader)
    except yaml.YAMLError as error:
        return offset, ["invalid YAML: " + str(error).splitlines()[0]]
    if not isinstance(data, dict):
        return offset, ["expected YAML mapping"]
    errors = []
    if data.get("name") != folder or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder):
        errors.append("name must match the kebab-case directory")
    if not isinstance(data.get("description"), str) or not data["description"].strip():
        errors.append("missing description")
    return offset, errors


LOCAL = re.compile(r"(?i)(?<![\w:])(?:[a-z]:[\\/]|\\\\[\w.-]+\\|/(?:users|home)/|\$HOME[\\/]|%USERPROFILE%[\\/])")
VERSION = re.compile(r"(?<![\w.])v?\d+\.\d+(?:\.\d+)*\b|@v\d+\b")
LINK = re.compile(r"\]\((<[^>]+>|[^\s)]+)(?:\s+[\"'][^)]*[\"'])?\)")


def inspect_lines(text, offset=0):
    """Yield line findings. Fenced samples are not live Markdown links."""
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if LOCAL.search(line):
            yield number, "review" if fence else "error", "local path"
        if VERSION.search(line):
            yield number, "review", "check version scope"
        if re.search(r"(必須|一律|強制).{0,10}(載入|安裝).{0,30}[`][a-z]+-[a-z-]+[`]", line):
            yield number, "review", "possible required peer skill"
        if number <= offset:
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif line.strip().rstrip(fence[0]) == "" and len(marker[1]) >= len(fence):
                fence = None
        if fence or marker:
            continue
        for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
            target = target.strip("<>")
            if re.match(r"^[a-zA-Z][\w+.-]*:|^//", target):
                continue
            path = unquote(re.split(r"[?#]", target)[0])
            if path:
                yield number, "link", path


def index_errors(index, folders):
    """Compare only the skill table, ignoring examples in the install guide."""
    section = re.search(r"^## 技能列表\s*$(.*?)(?=^## |\Z)", index, re.M | re.S)
    if not section:
        yield "missing skill table"
        return
    entries = Counter(re.findall(r"^\|\s*\*\*([a-z0-9-]+)\*\*\s*\|", section[1], re.M))
    for name in sorted(entries.keys() | folders.keys()):
        if name not in folders or entries[name] != 1:
            yield f"index mismatch: {name} ({entries[name]} entries)"


def audit(root):
    """Inspect local Markdown without executing any skill or accessing external URLs."""
    base = root / "skills"
    folders = {d.name: d for d in base.iterdir() if d.is_dir() and not d.name.startswith(".")}
    index = (root / "README.md").read_text(encoding="utf-8-sig")
    if not folders:
        yield "error", "skills", "no skills found"
    for error in index_errors(index, folders):
        yield "error", "README.md", error
    for name, folder in sorted(folders.items()):
        if not folder.resolve().is_relative_to(base.resolve()):
            yield "error", name, "skill points outside skills directory"
            continue
        main = folder / "SKILL.md"
        if not main.is_file():
            yield "error", str(main.relative_to(root)), "missing SKILL.md"
        for file in sorted(folder.rglob("*")):
            if file.suffix.lower() not in {".md", ".tpl"} or not file.is_file():
                continue
            label = file.relative_to(root).as_posix()
            if not file.resolve().is_relative_to(folder.resolve()):
                yield "error", label, "document outside skill"
                continue
            text = file.read_text(encoding="utf-8-sig")
            if file.suffix.lower() == ".tpl":
                for number, line in enumerate(text.splitlines(), 1):
                    if VERSION.search(line) or LOCAL.search(line):
                        yield "review", f"{label}:{number}", "check template version or path"
                continue
            offset = 0
            if file == main:
                offset, errors = metadata(text, name)
                for message in errors:
                    yield "error", label, message
            for number, kind, message in inspect_lines(text, offset):
                if kind == "link":
                    target = (file.parent / message).resolve()
                    if not target.is_relative_to(folder.resolve()):
                        kind, message = "review", "link outside skill"
                    elif not target.exists():
                        kind, message = "error", f"missing link: {message}"
                    else:
                        continue
                yield kind, f"{label}:{number}", message


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    counts = Counter()
    try:
        for kind, source, message in audit(args.root.resolve()):
            counts[kind] += 1
            print(f"{kind.upper()} {source}: {message}")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Cannot inspect repository: {error}", file=sys.stderr)
        return 2
    print(f"{counts['error']} errors, {counts['review']} review items")
    return int(bool(counts["error"]))


if __name__ == "__main__":
    sys.exit(main())
