import pstats
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def test_workload_repeats_fixed_names() -> None:
    with patch.object(sys, "path", [str(ROOT), *sys.path]):
        from profiling import greetings

    with patch.object(greetings, "greet") as greet:
        greetings.workload(6)

    assert [call.args[0] for call in greet.call_args_list] == [
        "Ada",
        "Grace",
        "Linus",
        "Margaret",
        "Ada",
        "Grace",
    ]


def test_cli_creates_readable_profile(tmp_path: Path) -> None:
    output = tmp_path / "greetings.pstats"
    result = subprocess.run(
        [sys.executable, "-m", "profiling.greetings", "--iterations", "7", "--output", str(output)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    assert "Profiled 7 greetings" in result.stdout
    assert "Top 20 by cumulative time" in result.stdout
    assert "Top 20 by internal time" in result.stdout
    assert result.stderr == ""
    stats = pstats.Stats(str(output))
    matches = [
        entry for (filename, _, name), entry in stats.stats.items()
        if Path(filename).parts[-2:] == ("greetings", "service.py") and name == "greet"
    ]
    assert len(matches) == 1
    assert matches[0][1] == 7  # total calls
    assert not any(name == "main" for _, _, name in stats.stats)


def test_cli_rejects_invalid_iterations(tmp_path: Path) -> None:
    for value in ("0", "-1", "not-a-number"):
        output = tmp_path / f"{value}.pstats"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "profiling.greetings",
                "--iterations",
                value,
                "--output",
                str(output),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode != 0
        assert "must be a positive integer" in result.stderr
        assert not output.exists()
