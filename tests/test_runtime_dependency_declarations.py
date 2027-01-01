"""Both declarations of the runtime dependencies name the same packages (F44).

requirements.txt is this repository's runtime set; [project.dependencies] is what
pre-commit installs for a consumer of the `validate-skills` hook. A package added
to one alone would be missing in the other place
(spec/project/project-structure/ §"Python development").
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENT = re.compile(r"^(?P<name>[A-Za-z0-9._-]+)\s*(?P<specifier>[^;#\s]*)")


def _parse(lines: list[str]) -> dict[str, str]:
    parsed = {}
    for line in lines:
        if line.strip() and not line.lstrip().startswith("#"):
            match = REQUIREMENT.match(line.strip())
            assert match, f"unreadable requirement: {line!r}"
            parsed[re.sub(r"[-_.]+", "-", match["name"]).lower()] = match["specifier"]
    return parsed


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


def test_requirements_and_package_metadata_agree() -> None:
    pinned = _parse((ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines())
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    declared = _parse(metadata["project"]["dependencies"])
    assert pinned, "requirements.txt lists no runtime dependency"
    assert pinned.keys() == declared.keys()
    for name, floor in declared.items():
        # Only the two forms in use; another form has to be added here on purpose.
        assert floor.startswith(">=") and pinned[name].startswith("=="), (name, floor, pinned[name])
        assert _version(pinned[name][2:]) >= _version(floor[2:]), name
