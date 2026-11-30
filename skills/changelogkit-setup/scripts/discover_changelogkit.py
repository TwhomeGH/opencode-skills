#!/usr/bin/env python3
"""跨平台探測 changelogkit 的安裝與 Python 環境。

輸出 JSON 到 stdout；診斷訊息只走 stderr。呼叫端應使用 `selected`，
不要假設 PATH 上的 `python` 就是安裝 changelogkit 的直譯器。
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SCHEMA = 1
VERSION_RE = re.compile(r"\d+\.\d+\.\d+")
TIMEOUT = 20


def _run(command, args, env=None):
    """執行外部命令並回傳 (returncode, 合併輸出)。"""
    merged = os.environ.copy()
    if env:
        merged.update({str(key): str(value) for key, value in env.items()})
    try:
        result = subprocess.run(
            [command, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=merged,
            timeout=TIMEOUT,
            check=False,
        )
        return result.returncode, (result.stdout or "") + (result.stderr or "")
    except (OSError, subprocess.SubprocessError) as error:
        return -1, str(error)


def _version(text):
    match = VERSION_RE.search(text or "")
    return match.group(0) if match else None


def _probe(kind, label, command, args, env=None, python=None):
    """實際執行 `--version`，保留無效候選而不是靜默丟掉。"""
    code, output = _run(command, [*args, "--version"], env=env)
    version = _version(output)
    return {
        "kind": kind,
        "label": label,
        "command": command,
        "args": list(args),
        "env": env or None,
        "python": python,
        "version": version,
        "valid": code == 0 and version is not None,
        "output": output.strip(),
    }


def _all_paths(name):
    """列出 PATH 上所有同名命令（Windows 用 where，其他平台用 which -a）。"""
    if os.name == "nt":
        code, output = _run("where.exe", [name])
    else:
        code, output = _run("which", ["-a", name])
    if code != 0:
        fallback = shutil.which(name)
        return [fallback] if fallback else []
    found = []
    for line in output.splitlines():
        path = line.strip()
        if path and path not in found:
            found.append(path)
    return found


def _python_names():
    """常見的 Python 命令名稱；實際存在與否由 PATH 檢查。"""
    names = ["python3", "python"]
    names.extend("python3.%d" % minor for minor in range(14, 7, -1))
    return names


def _windows_python_candidates():
    """Windows：用 py launcher 列出所有已安裝版本。"""
    code, output = _run("py", ["-0p"])
    if code != 0:
        return []
    found = []
    for line in output.splitlines():
        match = re.search(r"-V:(\d+\.\d+)", line)
        if not match:
            continue
        version = match.group(1)
        py_code, py_path = _run("py", ["-V:" + version, "-c", "import sys; print(sys.executable)"])
        python = py_path.strip() if py_code == 0 else None
        found.append(
            _probe(
                "py",
                "py -V:" + version,
                "py",
                ["-V:" + version, "-m", "changelogkit"],
                python=python,
            )
        )
    return found


def main():
    source = os.environ.get("CHANGELOGKIT_SRC", "").strip()
    candidates = []
    notes = []

    if source:
        source_root = Path(source).expanduser().resolve()
        if (source_root / "src" / "changelogkit" / "cli.py").is_file():
            candidates.append(
                _probe(
                    "source",
                    "CHANGELOGKIT_SRC",
                    sys.executable,
                    ["-m", "changelogkit"],
                    env={"PYTHONPATH": str(source_root / "src")},
                    python=sys.executable,
                )
            )
        else:
            notes.append("CHANGELOGKIT_SRC is set but src/changelogkit/cli.py was not found: %s" % source_root)

    for path in _all_paths("changelogkit"):
        candidates.append(_probe("console", "PATH", path, []))

    if os.name == "nt":
        candidates.extend(_windows_python_candidates())
    else:
        # 版本化命令（python3.13…）與 python3／python 都可能是不同環境。
        seen = set()
        for name in _python_names():
            for path in _all_paths(name):
                if path in seen:
                    continue
                seen.add(path)
                candidates.append(
                    _probe(
                        "python",
                        name,
                        path,
                        ["-m", "changelogkit"],
                        python=path,
                    )
                )

    current = sys.executable
    if current and not any(candidate.get("command") == current for candidate in candidates):
        candidates.append(
            _probe(
                "python",
                "current interpreter",
                current,
                ["-m", "changelogkit"],
                python=current,
            )
        )

    valid = [candidate for candidate in candidates if candidate["valid"]]
    selected = None
    source_valid = next((candidate for candidate in valid if candidate["kind"] == "source"), None)
    if source_valid:
        selected = source_valid
    elif valid:
        priority = {"console": 0, "py": 1, "python": 2}
        selected = sorted(
            valid,
            key=lambda candidate: (
                tuple(int(part) for part in candidate["version"].split(".")),
                -priority.get(candidate["kind"], 9),
            ),
            reverse=True,
        )[0]

    if len(valid) > 1:
        notes.append(
            "Multiple valid changelogkit installations found; selected one. Keep the selected interpreter/command for the whole task."
        )
    if not selected:
        notes.append("No valid changelogkit installation found. Install one or provide CHANGELOGKIT_SRC.")

    result = {
        "schema": SCHEMA,
        "selected": selected,
        "candidates": candidates,
        "notes": notes,
    }
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
