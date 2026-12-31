# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026, Ansible Project

"""
Test CLI argument parsing and behavior.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from antsibull_changelog import constants as C
from antsibull_changelog.cli import create_argparser, run


@pytest.mark.parametrize(
    "cli_args, expected_strict",
    [
        (["lint-changelog-yaml", "changelog.yaml"], False),
        (["lint-changelog-yaml", "--strict", "changelog.yaml"], True),
        (["lint-changelog-yaml", "--no-strict", "changelog.yaml"], False),
        (["lint-changelog-yaml", "--strict", "--no-strict", "changelog.yaml"], False),
        (["lint-changelog-yaml", "--no-strict", "--strict", "changelog.yaml"], True),
        (["lint-changelog-yaml", "changelog.yaml", "--strict"], True),
        (["lint-changelog-yaml", "changelog.yaml", "--no-strict"], False),
    ],
)
def test_lint_changelog_yaml_strict_option(
    cli_args: list[str], expected_strict: bool
) -> None:
    parser = create_argparser("antsibull-changelog")
    args = parser.parse_args(cli_args)
    assert args.strict is expected_strict


def test_lint_changelog_yaml_help_includes_no_strict(
    capsys: pytest.CaptureFixture[str],
) -> None:
    parser = create_argparser("antsibull-changelog")
    with pytest.raises(SystemExit) as exc_info:
        parser.parse_args(["lint-changelog-yaml", "--help"])
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "--strict" in captured.out
    assert "--no-strict" in captured.out


@pytest.mark.parametrize(
    "flags, expected_rc",
    [
        ([], C.RC_SUCCESS),
        (["--strict"], C.RC_INVALID_FRAGMENT),
        (["--no-strict"], C.RC_SUCCESS),
        (["--strict", "--no-strict"], C.RC_SUCCESS),
        (["--no-strict", "--strict"], C.RC_INVALID_FRAGMENT),
    ],
)
def test_run_lint_changelog_yaml_strict_flags(
    tmp_path: Path, flags: list[str], expected_rc: int
) -> None:
    changelog_yaml = tmp_path / "changelog.yaml"
    changelog_yaml.write_text(
        "ancestor: null\n"
        "extra_top_level_key: true\n"
        "releases:\n"
        "  1.0.0:\n"
        "    release_date: '2026-01-01'\n",
        encoding="utf-8",
    )
    rc = run(
        ["antsibull-changelog", "lint-changelog-yaml", *flags, str(changelog_yaml)]
    )
    assert rc == expected_rc
