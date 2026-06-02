"""CLI tests."""

import subprocess
import sys


def test_module_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "asb_jp_auctions", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "0.1.0" in result.stdout