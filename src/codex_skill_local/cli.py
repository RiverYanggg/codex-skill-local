from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import __version__
from .core import (
    SkillLocalError,
    apply_selection,
    default_library,
    ensure_project,
    library_tree,
    link_skill,
    project_root,
    project_skills_dir,
    project_status,
    remove_skill,
    resolve_skill_source,
)
from .tui import interactive_select


def parse_skill_names(values: list[str]) -> set[str]:
    return {name.strip() for item in values for name in item.split(",") if name.strip()}


def print_lines(lines: list[str]) -> None:
    for line in lines:
        print(line)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codex-skill-local",
        description="Manage project-local Codex skills from a categorized local library.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--library", type=Path, default=default_library(), help="Skill library root. Defaults to CODEX_SKILL_LIBRARY or ~/skill-library.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Initialize project .codex/skills and optionally open the selector.")
    init.add_argument("project_dir", nargs="?")
    init.add_argument("--no-select", action="store_true", help="Only create .codex/skills.")

    select = subparsers.add_parser("select", help="Select project skills interactively or with --skills.")
    select.add_argument("project_dir", nargs="?")
    select.add_argument("--skills", action="append", default=[], help="Comma-separated skill names or repeatable option.")
    select.add_argument("--sync", action="store_true", help="Remove library-managed skills not listed in --skills.")

    status = subparsers.add_parser("status", help="Show enabled project skills.")
    status.add_argument("project_dir", nargs="?")

    list_cmd = subparsers.add_parser("list", help="Alias for status.")
    list_cmd.add_argument("project_dir", nargs="?")

    add = subparsers.add_parser("add", help="Enable one skill by path, name, or category/name.")
    add.add_argument("skill")
    add.add_argument("project_dir", nargs="?")

    remove = subparsers.add_parser("remove", help="Disable one project skill by name.")
    remove.add_argument("skill_name")
    remove.add_argument("project_dir", nargs="?")

    library = subparsers.add_parser("library", help="Inspect the skill library.")
    library_sub = library.add_subparsers(dest="library_command", required=True)
    library_sub.add_parser("tree", help="Print skills grouped by category.")
    library_sub.add_parser("list", help="Alias for tree.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    library = args.library.expanduser().resolve(strict=False)

    try:
        if args.command == "init":
            root = project_root(args.project_dir)
            ensure_project(root)
            print(f"Initialized {project_skills_dir(root)}")
            if args.no_select:
                return 0
            if sys.stdin.isatty() and sys.stdout.isatty():
                print_lines(interactive_select(root, library, sync=True) or [])
            else:
                print("Run `codex-skill-local select` in an interactive terminal to choose skills.")
        elif args.command == "select":
            root = project_root(args.project_dir)
            ensure_project(root)
            names = parse_skill_names(args.skills)
            if names or not (sys.stdin.isatty() and sys.stdout.isatty()):
                if not names:
                    print("No skills selected. Use --skills name1,name2 or run in an interactive terminal.")
                    return 0
                print_lines(apply_selection(root, library, names, sync=args.sync))
            else:
                print_lines(interactive_select(root, library, sync=True) or [])
        elif args.command in {"status", "list"}:
            print_lines(project_status(project_root(args.project_dir)))
        elif args.command == "add":
            root = project_root(args.project_dir)
            source = resolve_skill_source(args.skill, library)
            print(link_skill(root, source))
        elif args.command == "remove":
            print(remove_skill(project_root(args.project_dir), args.skill_name))
        elif args.command == "library":
            print_lines(library_tree(library))
        return 0
    except SkillLocalError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
