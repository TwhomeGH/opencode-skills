"""Local inventory only. Supply skill roots and instruction files explicitly."""

from pathlib import Path
import argparse
import re


def read(path):
    return path.read_text(encoding="utf-8-sig")


def size(text):
    return len(text.encode())


def audit(root, files):
    metadata = total = 0
    sizes = {}
    for path in sorted(root.glob("*/SKILL.md")):
        text = read(path)
        match = re.match(r"^---\n(.*?)^---\s*$", text, re.M | re.S)
        if not match:
            raise ValueError(path.name)
        metadata += size(match[1])
        total += size(text)
        sizes[path.parent.name] = size(text)
    print("skills, total, metadata", len(sizes), total, metadata)
    print("largest", sorted(sizes.items(), key=lambda x: -x[1])[:5])
    for file in files:
        text = read(file)
        print(
            file.parent.name,
            size(text),
            len(text.splitlines()),
            sum(s.startswith("- ") for s in text.splitlines()),
        )
        for section in re.split(r"(?m)(?=^## )", text):
            if section.startswith("## "):
                print(section.splitlines()[0], size(section))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("files", type=Path, nargs="+")
    args = parser.parse_args()
    audit(args.root, args.files)
