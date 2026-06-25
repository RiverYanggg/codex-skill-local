# codex-skill-local

[简体中文](./README.zh-CN.md) | English

`codex-skill-local` is a small CLI for managing Codex skills per project.
It keeps optional skills out of your global Codex home and lets each repository
enable only the skills it actually needs.

The tool is built around a categorized skill library:

```text
~/skill-library/
  frontend-design/
    taste-skill/
    redesign-skill/
  diagram/
    drawio-skill/
  research/
    paper-fetch-skill/
```

Any directory containing `SKILL.md` is treated as a skill. Its parent directory
is treated as the category shown in the selector.

## Features

- Project-local skill enablement via `<project>/.codex/skills`
- Categorized skill library with nested folders
- Interactive terminal selector with keyboard navigation
- Category-level all/none toggles
- Re-run selector to edit existing project selections
- Non-interactive setup for scripts and dotfile automation
- Metadata file at `<project>/.codex/project-skills.toml`
- No runtime dependencies beyond Python standard library

## Install

From a local checkout:

```bash
python3 -m pip install -e .
```

Or run from source directly:

```bash
PYTHONPATH=src python3 -m codex_skill_local.cli --help
```

## Quick Start

Create or point to a skill library:

```bash
mkdir -p ~/skill-library/frontend-design
ln -s ~/.codex/skills/drawio-skill ~/skill-library/diagram/drawio-skill
```

Inspect the library:

```bash
codex-skill-local library tree
```

Initialize a project and choose skills:

```bash
cd /path/to/project
codex-skill-local init
```

Start Codex with the project-local home:

```bash
codex-project
```

`codex-project` is a companion launcher that sets `CODEX_HOME` to
`<project>/.codex` before starting Codex. If you do not use a project-local
`CODEX_HOME`, Codex will continue reading skills from the global home.

## Selector Keys

- `Up` / `Down`: move through categories and skills
- `Space`: toggle a skill; on a category row, toggle all skills in that category
- `Enter`: apply the current checked state
- `Tab`: fold or unfold a category
- `a`: toggle all skills in the current category
- `s`: show only selected skills
- `/`: filter by name, category, or description
- `q` / `Esc`: exit without applying changes

Category rows show selection progress:

```text
- [none] frontend-design (0/13)
- [some] frontend-design (4/13)
- [all] frontend-design (13/13)
```

Run the selector again to edit a project. Enabled library skills start checked;
uncheck a skill and press `Enter` to remove it from the project.

## Commands

Initialize project state:

```bash
codex-skill-local init [project_dir]
codex-skill-local init --no-select [project_dir]
```

Select skills interactively:

```bash
codex-skill-local select [project_dir]
```

Select skills non-interactively:

```bash
codex-skill-local select --skills taste-skill,redesign-skill --sync [project_dir]
```

Add or remove one skill:

```bash
codex-skill-local add frontend-design/taste-skill [project_dir]
codex-skill-local add /absolute/path/to/skill [project_dir]
codex-skill-local remove taste-skill [project_dir]
```

Inspect project or library state:

```bash
codex-skill-local status [project_dir]
codex-skill-local library tree
```

Override the library root:

```bash
CODEX_SKILL_LIBRARY=/path/to/skill-library codex-skill-local library tree
codex-skill-local --library /path/to/skill-library select
```

## Project Metadata

Every applied selection writes:

```text
<project>/.codex/project-skills.toml
```

Example:

```toml
[selection]
source_library = "/Users/example/skill-library"
last_updated = "2026-06-25T11:30:30+00:00"
selected = [
  "drawio-skill",
  "taste-skill",
]
```

## Development

Run tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

Run from source without installing:

```bash
PYTHONPATH=src python3 -m codex_skill_local.cli library tree
```

## Design Notes

The project uses symlinks instead of copying skill folders. This keeps skill
updates centralized in the library while each project controls which skills are
visible to Codex.

Interactive mode is intentionally sync-based: the checked state is the desired
project state for library-managed skills. Non-interactive mode only removes
unlisted library skills when `--sync` is provided.

## License

MIT
