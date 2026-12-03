#!/usr/bin/env python3
"""Adapt synced skills for the plugin directory.

Run by sync-skills.sh after it copies skills from render-oss/skills. Safe to
run again on an already exported tree. Steps:

1. Replace remote Render CLI installer commands with a link to the official
   installation instructions, then fail if any remote installer remains.
2. Move reference files that several skills carry byte-for-byte into one
   shared folder, and point each skill's mentions of them there. Upstream
   copies shared references into every skill on purpose; the plugin only
   needs one copy of each.
3. Fail if any relative Markdown link no longer resolves.

Usage: export-skills.py <plugin-root>
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

SKILLS_DIR = "skills"
SHARED_DIR = "shared/references"
CLI_DOCS = "https://render.com/docs/cli#1-install-or-upgrade"

# A one-line install instruction: "- Linux/macOS: `curl ... install.sh | sh`".
INSTALLER_LINE = re.compile(
    r"^- Linux/macOS: .*https://raw\.githubusercontent\.com/render-oss/cli/\S*install\.sh.*$",
    re.MULTILINE,
)
# A GitHub Actions step named "Install Render CLI": the "- name:" line and
# every line indented deeper than it.
INSTALLER_STEP = re.compile(
    r"^(?P<indent>[ \t]*)- name: Install Render CLI\n(?:(?P=indent)[ \t]+\S.*\n)*",
    re.MULTILINE,
)
# A parenthetical aside about the installer script, such as "(remember
# `export PATH=...` after `install.sh` on Linux)". It no longer applies once
# installation points at the docs.
INSTALLER_ASIDE = re.compile(r"[ \t]*\([^()\n]*install\.sh[^()\n]*\)")
# What must not ship: a downloaded installer script, or a shell fed a script.
FORBIDDEN = re.compile(r"install\.sh|\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|sudo\s+(?:ba|z)?sh\b")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")


def fail(problems: list[str], heading: str) -> None:
    print(f"export-skills: {heading}", file=sys.stderr)
    for problem in problems:
        print(f"  {problem}", file=sys.stderr)
    sys.exit(1)


def markdown_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.md") if p.is_file())


def replace_installers(root: Path) -> None:
    def step(match: re.Match[str]) -> str:
        if "install.sh" not in match.group(0):
            return match.group(0)
        indent = match.group("indent")
        return (
            f"{indent}# Add a step that installs the Render CLI on the runner, following\n"
            f"{indent}# {CLI_DOCS}\n"
        )

    for doc in markdown_files(root / SKILLS_DIR):
        text = doc.read_text()
        new = INSTALLER_LINE.sub(
            f"- Linux/macOS: follow the [Render CLI installation instructions]({CLI_DOCS}).",
            text,
        )
        new = INSTALLER_STEP.sub(step, new)
        new = INSTALLER_ASIDE.sub("", new)
        if new != text:
            doc.write_text(new)
            print(f"  installer replaced: {doc.relative_to(root)}")

    leftovers = [
        f"{path.relative_to(root)}:{n}: {line.strip()}"
        for path in sorted((root / SKILLS_DIR).rglob("*"))
        if path.is_file()
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1)
        if FORBIDDEN.search(line)
    ]
    if leftovers:
        fail(leftovers, "remote installer commands remain; extend replace_installers()")


def dedupe_references(root: Path) -> None:
    shared = root / SHARED_DIR
    groups: dict[tuple[str, str], list[Path]] = defaultdict(list)
    for ref in sorted((root / SKILLS_DIR).glob("*/references/*.md")):
        digest = hashlib.sha256(ref.read_bytes()).hexdigest()
        groups[(ref.name, digest)].append(ref)

    # One shared file per name: if copies have drifted, share the largest
    # identical group and leave the others in their skills.
    chosen: dict[str, list[Path]] = {}
    for (name, _), copies in groups.items():
        if len(copies) > 1 and len(copies) > len(chosen.get(name, [])):
            chosen[name] = copies

    for name, copies in sorted(chosen.items()):
        target = shared / name
        content = copies[0].read_bytes()
        if target.exists() and target.read_bytes() != content:
            fail([str(target.relative_to(root))], "shared file exists with other content")
        shared.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        for copy in copies:
            copy.unlink()
            point_mentions_at(copy, target)
        print(f"  shared {name} ({len(copies)} copies)")


def point_mentions_at(removed: Path, target: Path) -> None:
    """Rewrite mentions of a removed copy, in its own skill, to the shared file."""
    skill_dir = removed.parent.parent
    # A path token ending in the file name, not part of a URL or longer name.
    mention = re.compile(
        r"(?<![\w./:-])((?:\.{1,2}/)?(?:[\w.-]+/)*" + re.escape(removed.name) + r")(?![\w-])"
    )
    for doc in markdown_files(skill_dir):
        text = doc.read_text()

        def repoint(match: re.Match[str]) -> str:
            resolved = Path(os.path.normpath(doc.parent / match.group(1)))
            is_link_text = text[match.start() - 1 : match.start()] == "[" and text[
                match.end() : match.end() + 2
            ] == "]("
            if resolved != removed or is_link_text:
                return match.group(0)
            return os.path.relpath(target, doc.parent)

        new = mention.sub(repoint, text)
        if new != text:
            doc.write_text(new)


def check_links(root: Path) -> None:
    broken = []
    for doc in markdown_files(root / SKILLS_DIR) + markdown_files(root / SHARED_DIR):
        for n, line in enumerate(doc.read_text().splitlines(), 1):
            for target in MD_LINK.findall(line):
                if re.match(r"[a-z][a-z0-9+.-]*:|#", target):
                    continue
                path = target.split("#", 1)[0]
                if path and not (doc.parent / path).exists():
                    broken.append(f"{doc.relative_to(root)}:{n}: {target}")
    if broken:
        fail(broken, "relative links that do not resolve")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    root = Path(sys.argv[1]).resolve()
    replace_installers(root)
    dedupe_references(root)
    check_links(root)
    print("export-skills: done")


if __name__ == "__main__":
    main()
