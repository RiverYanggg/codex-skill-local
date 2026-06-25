from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from codex_skill_local.cli import main


def make_skill(root: Path, category: str, name: str) -> None:
    path = root / category / name
    path.mkdir(parents=True)
    (path / "SKILL.md").write_text("---\ndescription: Demo\n---\n", encoding="utf-8")


class CliTests(unittest.TestCase):
    def test_cli_noninteractive_select(self) -> None:
        with TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            library = tmp_path / "library"
            project = tmp_path / "project"
            make_skill(library, "frontend", "taste")

            with patch("sys.stdout") as stdout:
                code = main(["--library", str(library), "select", str(project), "--skills", "taste", "--sync"])

            self.assertEqual(code, 0)
            self.assertTrue((project / ".codex" / "skills" / "taste").is_symlink())
            output = "".join(call.args[0] for call in stdout.write.call_args_list if call.args)
            self.assertIn("Added taste", output)

    def test_cli_library_tree(self) -> None:
        with TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            make_skill(library, "frontend", "taste")

            with patch("sys.stdout") as stdout:
                code = main(["--library", str(library), "library", "tree"])

            self.assertEqual(code, 0)
            output = "".join(call.args[0] for call in stdout.write.call_args_list if call.args)
            self.assertIn("[frontend]", output)
            self.assertIn("taste", output)


if __name__ == "__main__":
    unittest.main()
