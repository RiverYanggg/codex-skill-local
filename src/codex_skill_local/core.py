from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import shutil


DEFAULT_LIBRARY = Path(os.environ.get("CODEX_SKILL_LIBRARY", "~/skill-library")).expanduser()


@dataclass(frozen=True)
class Skill:
    name: str
    category: str
    path: Path
    description: str = ""


class SkillLocalError(RuntimeError):
    pass


def project_root(value: str | None = None) -> Path:
    if value:
        return Path(value).expanduser().resolve(strict=False)
    return Path.cwd().resolve()


def project_home(root: Path) -> Path:
    return root / ".codex"


def project_skills_dir(root: Path) -> Path:
    return project_home(root) / "skills"


def ensure_project(root: Path) -> None:
    project_skills_dir(root).mkdir(parents=True, exist_ok=True)


def default_library() -> Path:
    return DEFAULT_LIBRARY.resolve(strict=False)


def extract_description(skill_md: Path) -> str:
    try:
        lines = skill_md.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""

    in_frontmatter = False
    for line in lines[:100]:
        stripped = line.strip()
        if stripped == "---":
            in_frontmatter = not in_frontmatter
            continue
        if in_frontmatter and stripped.startswith("description:"):
            return stripped.split(":", 1)[1].strip().strip('"').strip("'")

    for line in lines:
        stripped = line.strip()
        if stripped and stripped != "---" and not stripped.startswith("#"):
            return stripped[:160]
    return ""


def scan_library(library: Path) -> list[Skill]:
    library = library.expanduser().resolve(strict=False)
    if not library.exists():
        return []

    skill_files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(library, followlinks=True):
        if "SKILL.md" in filenames:
            skill_files.append(Path(dirpath) / "SKILL.md")
            dirnames[:] = []

    skills: list[Skill] = []
    for skill_md in sorted(skill_files):
        skill_path = skill_md.parent.resolve(strict=False)
        display_path = Path(os.path.relpath(skill_md.parent, library))
        parts = display_path.parts
        category = parts[0] if len(parts) > 1 else "uncategorized"
        skills.append(
            Skill(
                name=skill_path.name,
                category=category,
                path=skill_path,
                description=extract_description(skill_md),
            )
        )

    seen: dict[str, Path] = {}
    duplicates: list[str] = []
    for skill in skills:
        existing = seen.get(skill.name)
        if existing and existing != skill.path:
            duplicates.append(skill.name)
        seen[skill.name] = skill.path
    if duplicates:
        names = ", ".join(sorted(set(duplicates)))
        raise SkillLocalError(f"Duplicate skill names in library: {names}")

    return sorted(skills, key=lambda item: (item.category, item.name))


def list_project_skills(root: Path) -> list[Path]:
    skills_dir = project_skills_dir(root)
    if not skills_dir.exists():
        return []
    return sorted(path for path in skills_dir.iterdir() if path.is_dir() or path.is_symlink())


def enabled_skill_names(root: Path) -> set[str]:
    return {path.name for path in list_project_skills(root)}


def is_skill_dir(path: Path) -> bool:
    return path.is_dir() and (path / "SKILL.md").is_file()


def resolve_skill_source(value: str, library: Path) -> Path:
    candidate = Path(value).expanduser()
    if candidate.exists():
        return candidate.resolve(strict=False)

    for skill in scan_library(library):
        if value == skill.name or value == f"{skill.category}/{skill.name}":
            return skill.path
    raise SkillLocalError(f"Skill not found as path or library name: {value}")


def link_skill(root: Path, source: Path, *, replace: bool = False) -> str:
    source = source.expanduser().resolve(strict=False)
    if not is_skill_dir(source):
        raise SkillLocalError(f"Not a skill directory (missing SKILL.md): {source}")

    ensure_project(root)
    target = project_skills_dir(root) / source.name
    if target.exists() or target.is_symlink():
        if not replace:
            return f"Skill already exists in project: {target}"
        unlink_project_skill(target)
    target.symlink_to(source, target_is_directory=True)
    return f"Added {source.name} -> {target}"


def unlink_project_skill(target: Path) -> None:
    if target.is_dir() and not target.is_symlink():
        shutil.rmtree(target)
    else:
        target.unlink()


def remove_skill(root: Path, skill_name: str) -> str:
    target = project_skills_dir(root) / skill_name
    if not target.exists() and not target.is_symlink():
        raise SkillLocalError(f"Skill not found in project: {target}")
    unlink_project_skill(target)
    return f"Removed {skill_name} from {root}"


def apply_selection(root: Path, library: Path, selected_names: set[str], *, sync: bool) -> list[str]:
    ensure_project(root)
    skills = scan_library(library)
    by_name = {skill.name: skill for skill in skills}
    unknown = sorted(name for name in selected_names if name not in by_name)
    if unknown:
        raise SkillLocalError(f"Unknown skill(s): {', '.join(unknown)}")

    messages: list[str] = []
    selected = [by_name[name] for name in sorted(selected_names)]
    for skill in selected:
        messages.append(link_skill(root, skill.path))

    if sync:
        selected_set = {skill.name for skill in selected}
        library_names = set(by_name)
        for entry in list_project_skills(root):
            if entry.name in library_names and entry.name not in selected_set:
                messages.append(remove_skill(root, entry.name))

    write_selection_metadata(root, library, selected)
    return messages


def write_selection_metadata(root: Path, library: Path, selected: list[Skill]) -> None:
    ensure_project(root)
    lines = [
        "[selection]",
        f'source_library = "{library.expanduser().resolve(strict=False)}"',
        f'last_updated = "{datetime.now(timezone.utc).isoformat()}"',
        "selected = [",
    ]
    for skill in sorted(selected, key=lambda item: item.name):
        lines.append(f'  "{skill.name}",')
    lines.append("]")
    (project_home(root) / "project-skills.toml").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def project_status(root: Path) -> list[str]:
    lines = [
        f"Project root: {root}",
        f"CODEX_HOME:   {project_home(root)}",
        f"Skills dir:   {project_skills_dir(root)}",
    ]
    entries = list_project_skills(root)
    if not entries:
        lines.append(f"No project skills: {project_skills_dir(root)}")
        return lines
    lines.extend(str(entry) for entry in entries)
    return lines


def library_tree(library: Path) -> list[str]:
    skills = scan_library(library)
    lines = [f"Skill library: {library.expanduser().resolve(strict=False)}"]
    if not skills:
        lines.append("No skills found.")
        return lines

    current = None
    for skill in skills:
        if skill.category != current:
            current = skill.category
            lines.append("")
            lines.append(f"[{current}]")
        description = f" - {skill.description}" if skill.description else ""
        lines.append(f"  {skill.name}{description}")
    return lines
