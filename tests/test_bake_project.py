# test_bake_project.py for ansible-galaxy-cookiecutter
#
# SPDX-FileCopyrightText: Copyright (c) 2025-2026, Jared W. Cook
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


from pytest_cookies.plugin import Cookies


def test_bake_with_defaults(cookies: Cookies) -> None:
    """Ensure the template bakes correctly with default context."""
    result = cookies.bake()
    assert result.exit_code == 0
    assert result.exception is None
    assert result.project_path.is_dir()

    # Optional sanity checks
    project_name = result.project_path.name
    assert project_name  # non-empty
    test_file = result.project_path / "LICENSE.md"
    assert test_file.exists()

    # Execution environment support: the dependency files ansible-builder reads, and ansible-navigator's settings.
    for name in (
        "meta/execution-environment.yml",
        "meta/ee-requirements.txt",
        "meta/ee-bindep.txt",
        "ansible-navigator.yml",
    ):
        rendered = (result.project_path / name).read_text(encoding="utf-8")
        assert "cookiecutter" not in rendered, name
    assert 'python: "meta/ee-requirements.txt"' in (result.project_path / "meta/execution-environment.yml").read_text(
        encoding="utf-8"
    )
    assert '"ansible-navigator.yml"' in (result.project_path / "galaxy.yml").read_text(encoding="utf-8")


def test_bake_with_custom_name(cookies: Cookies) -> None:
    """Ensure custom project_name works."""
    result = cookies.bake(extra_context={"project_name": "Test Project"})
    print(result)
    assert result.exit_code == 0
    assert result.exception is None
    assert result.project_path.is_dir()
    assert result.project_path.name == "example.test_project"


def test_commercial_licence_choice(cookies: Cookies) -> None:
    """The commercial choice generates; README and LICENSE.md name the same licence."""
    result = cookies.bake(
        extra_context={
            "license": "LicenseRef-CooksCodeInc-Source-Code-Commercial",
        }
    )
    assert result.exit_code == 0, result.exception
    root = result.project_path
    licence = "Cook's Code, Inc. Source Code Commercial Licence"
    assert licence in (root / "LICENSE.md").read_text(encoding="utf-8")[:200]
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert f"licensed under the **{licence}**" in readme
