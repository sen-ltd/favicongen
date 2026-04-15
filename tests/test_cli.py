from __future__ import annotations

from pathlib import Path

import pytest

from favicongen.cli import main


def test_cli_help(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    assert "favicongen" in out


def test_cli_success_svg(
    svg_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out_dir = tmp_path / "out"
    rc = main([str(svg_file), "--out", str(out_dir)])
    assert rc == 0
    assert (out_dir / "favicon.ico").is_file()
    assert "Generated" in capsys.readouterr().out


def test_cli_verbose_lists_files(
    svg_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out_dir = tmp_path / "out"
    rc = main([str(svg_file), "--out", str(out_dir), "--verbose"])
    assert rc == 0
    output = capsys.readouterr().out
    assert "favicon.ico" in output
    assert "site.webmanifest" in output
    assert "Total:" in output


def test_cli_dry_run_no_files(
    svg_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out_dir = tmp_path / "out"
    rc = main([str(svg_file), "--out", str(out_dir), "--dry-run"])
    assert rc == 0
    assert not out_dir.exists()
    assert "Would generate" in capsys.readouterr().out


def test_cli_missing_input_exit_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rc = main([str(tmp_path / "nope.svg"), "--out", str(tmp_path / "o")])
    assert rc == 1
    assert "error" in capsys.readouterr().err.lower()


def test_cli_small_png_exit_1(
    small_png_file: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main([str(small_png_file), "--out", str(tmp_path / "o")])
    assert rc == 1
    assert "at least 512" in capsys.readouterr().err


def test_cli_bad_hex_exit_2(
    svg_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exc:
        main(
            [
                str(svg_file),
                "--out",
                str(tmp_path / "o"),
                "--theme-color",
                "not-a-color",
            ]
        )
    assert exc.value.code == 2


def test_cli_name_defaults_to_stem(
    svg_file: Path, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    rc = main([str(svg_file), "--out", str(out_dir)])
    assert rc == 0
    manifest_text = (out_dir / "site.webmanifest").read_text()
    assert svg_file.stem in manifest_text


def test_cli_explicit_name(
    svg_file: Path, tmp_path: Path
) -> None:
    out_dir = tmp_path / "out"
    rc = main(
        [
            str(svg_file),
            "--out",
            str(out_dir),
            "--name",
            "SEN Portfolio",
            "--short-name",
            "SEN",
        ]
    )
    assert rc == 0
    manifest = (out_dir / "site.webmanifest").read_text()
    assert "SEN Portfolio" in manifest
    assert '"short_name": "SEN"' in manifest
