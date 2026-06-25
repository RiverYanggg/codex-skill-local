from __future__ import annotations

import curses
from pathlib import Path

from .core import Skill, apply_selection, enabled_skill_names, scan_library


def interactive_select(root: Path, library: Path, *, sync: bool = True) -> list[str] | None:
    skills = scan_library(library)
    if not skills:
        return [f"No skills found in {library}"]

    initial = enabled_skill_names(root)

    def run(stdscr: curses.window) -> set[str] | None:
        curses.curs_set(0)
        selected = set(initial)
        cursor = 0
        collapsed: set[str] = set()
        search = ""
        selected_only = False

        def visible_rows() -> list[tuple[str, str | Skill]]:
            rows: list[tuple[str, str | Skill]] = []
            filtered = [
                skill
                for skill in skills
                if not search
                or search.lower() in skill.name.lower()
                or search.lower() in skill.category.lower()
                or search.lower() in skill.description.lower()
            ]
            if selected_only:
                filtered = [skill for skill in filtered if skill.name in selected]
            for category in sorted({skill.category for skill in filtered}):
                rows.append(("category", category))
                if category not in collapsed:
                    rows.extend(("skill", skill) for skill in filtered if skill.category == category)
            return rows

        def category_skill_names(category: str) -> set[str]:
            return {skill.name for skill in skills if skill.category == category}

        def toggle_category(category: str) -> None:
            category_names = category_skill_names(category)
            if category_names <= selected:
                selected.difference_update(category_names)
            else:
                selected.update(category_names)

        while True:
            stdscr.erase()
            height, width = stdscr.getmaxyx()
            rows = visible_rows()
            cursor = max(0, min(cursor, len(rows) - 1))
            header = "Select project skills  Space: toggle/all  Enter: apply  Tab: fold  a: all category  s: selected  /: search  q: quit"
            stdscr.addnstr(0, 0, header, max(1, width - 1), curses.A_BOLD)
            if search:
                stdscr.addnstr(1, 0, f"Search: {search}", max(1, width - 1))
            elif selected_only:
                stdscr.addnstr(1, 0, "Filter: selected only", max(1, width - 1))
            else:
                stdscr.addnstr(1, 0, "Unchecked enabled library skills will be removed on apply.", max(1, width - 1))

            top = max(0, cursor - max(1, height - 5))
            for screen_y, row_index in enumerate(range(top, min(len(rows), top + height - 3)), start=2):
                kind, value = rows[row_index]
                active = curses.A_REVERSE if row_index == cursor else curses.A_NORMAL
                if kind == "category":
                    category = str(value)
                    marker = "+" if category in collapsed else "-"
                    category_names = category_skill_names(category)
                    selected_count = len(category_names & selected)
                    total_count = len(category_names)
                    state = "all" if selected_count == total_count else "some" if selected_count else "none"
                    text = f"{marker} [{state}] {category} ({selected_count}/{total_count})"
                    stdscr.addnstr(screen_y, 0, text, max(1, width - 1), active | curses.A_BOLD)
                else:
                    skill = value
                    assert isinstance(skill, Skill)
                    mark = "on" if skill.name in selected else "  "
                    desc = f"  {skill.description}" if skill.description else ""
                    text = f"  [{mark}] {skill.name:<28}{desc}"
                    stdscr.addnstr(screen_y, 0, text, max(1, width - 1), active)

            stdscr.refresh()
            key = stdscr.getch()
            if key in (curses.KEY_UP, ord("k")):
                cursor -= 1
            elif key in (curses.KEY_DOWN, ord("j")):
                cursor += 1
            elif key in (ord("q"), 27):
                return None
            elif key in (10, 13):
                return selected
            elif key == ord(" "):
                if rows and rows[cursor][0] == "category":
                    toggle_category(str(rows[cursor][1]))
                elif rows and rows[cursor][0] == "skill":
                    skill = rows[cursor][1]
                    assert isinstance(skill, Skill)
                    if skill.name in selected:
                        selected.remove(skill.name)
                    else:
                        selected.add(skill.name)
            elif key == 9:
                if rows and rows[cursor][0] == "category":
                    category = str(rows[cursor][1])
                    if category in collapsed:
                        collapsed.remove(category)
                    else:
                        collapsed.add(category)
            elif key == ord("a"):
                if rows:
                    _, value = rows[cursor]
                    category = value.category if isinstance(value, Skill) else str(value)
                    toggle_category(category)
            elif key == ord("s"):
                selected_only = not selected_only
                cursor = 0
            elif key == ord("/"):
                curses.echo()
                stdscr.addnstr(1, 0, "Search: ", max(1, width - 1))
                stdscr.clrtoeol()
                try:
                    search = stdscr.getstr(1, 8, 80).decode("utf-8").strip()
                finally:
                    curses.noecho()

    chosen = curses.wrapper(run)
    if chosen is None:
        return ["Selection cancelled."]
    return apply_selection(root, library, chosen, sync=sync)
