from pathlib import Path
import unittest
from tempfile import TemporaryDirectory

from codex_skill_local.core import (
    SkillLocalError,
    apply_selection,
    enabled_skill_names,
    extract_description,
    link_skill,
    scan_library,
)


def make_skill(root: Path, category: str, name: str, description: str = "Test skill") -> Path:
    path = root / category / name
    path.mkdir(parents=True)
    (path / "SKILL.md").write_text(f"---\ndescription: {description}\n---\n\n# {name}\n", encoding="utf-8")
    return path


class CoreTests(unittest.TestCase):
    def test_scan_library_groups_by_parent_category(self) -> None:
        with TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            make_skill(library, "frontend", "taste", "Frontend taste")
            make_skill(library, "diagram", "drawio", "Diagram generation")

            skills = scan_library(library)

            self.assertEqual(
                [(skill.category, skill.name, skill.description) for skill in skills],
                [
                    ("diagram", "drawio", "Diagram generation"),
                    ("frontend", "taste", "Frontend taste"),
                ],
            )

    def test_link_skill_enables_project_skill(self) -> None:
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            library = tmp_path / "library"
            source = make_skill(library, "frontend", "taste")
            project = tmp_path / "project"

            message = link_skill(project, source)

            self.assertIn("Added taste", message)
            self.assertTrue((project / ".codex" / "skills" / "taste").is_symlink())
            self.assertEqual(enabled_skill_names(project), {"taste"})

    def test_apply_selection_sync_removes_unselected_library_skills(self) -> None:
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            library = tmp_path / "library"
            make_skill(library, "frontend", "taste")
            make_skill(library, "frontend", "redesign")
            project = tmp_path / "project"

            apply_selection(project, library, {"taste", "redesign"}, sync=True)
            apply_selection(project, library, {"taste"}, sync=True)

            self.assertEqual(enabled_skill_names(project), {"taste"})
            metadata = (project / ".codex" / "project-skills.toml").read_text(encoding="utf-8")
            self.assertIn('"taste"', metadata)
            self.assertNotIn('"redesign"', metadata)

    def test_apply_selection_rejects_unknown_skill(self) -> None:
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            library = tmp_path / "library"
            make_skill(library, "frontend", "taste")

            with self.assertRaises(SkillLocalError):
                apply_selection(tmp_path / "project", library, {"missing"}, sync=True)

    def test_extract_description_falls_back_to_body(self) -> None:
        with TemporaryDirectory() as tmp:
            skill_md = Path(tmp) / "SKILL.md"
            skill_md.write_text("# Title\n\nUseful body description.\n", encoding="utf-8")

            self.assertEqual(extract_description(skill_md), "Useful body description.")


if __name__ == "__main__":
    unittest.main()
