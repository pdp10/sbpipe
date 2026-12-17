# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT

from pathlib import Path

import pytest
from click.testing import CliRunner

from sbpipe import sbpipe_cleanup


def test_cleanup_removes_artifacts_and_preserves_sources(tmp_path: Path) -> None:
    pycache = tmp_path / "pkg" / "__pycache__"
    pycache.mkdir(parents=True)
    (pycache / "mod.cpython-314.pyc").write_bytes(b"bytecode")
    (tmp_path / "pkg" / "mod.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "pkg" / "mod.pyc").write_bytes(b"old")
    (tmp_path / "pkg" / "backup.txt~").write_text("tmp", encoding="utf-8")

    copasi_dir = tmp_path / "tests" / "data" / "copasi"
    for art in ("Results", "log", "work", ".nextflow"):
        d = copasi_dir / art
        d.mkdir(parents=True)
        (d / "dummy.txt").write_text("temp", encoding="utf-8")
    (copasi_dir / ".nextflow.log").write_text("nf log", encoding="utf-8")
    models_dir = copasi_dir / "Models"
    models_dir.mkdir(parents=True)
    (models_dir / "model.cps").write_text("<COPASI/>", encoding="utf-8")

    sbpipe_cleanup.cleanup(tmp_path)

    assert not pycache.exists()
    assert not (tmp_path / "pkg" / "mod.pyc").exists()
    assert not (tmp_path / "pkg" / "backup.txt~").exists()
    assert not (copasi_dir / "Results").exists()
    assert not (copasi_dir / "log").exists()
    assert not (copasi_dir / "work").exists()
    assert not (copasi_dir / ".nextflow").exists()
    assert not (copasi_dir / ".nextflow.log").exists()
    # Sources and model files are preserved
    assert (tmp_path / "pkg" / "mod.py").exists()
    assert (models_dir / "model.cps").exists()


def test_cleanup_handles_missing_tests_data_and_missing_root(tmp_path: Path) -> None:
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    sbpipe_cleanup.cleanup(empty_dir)

    with pytest.raises(FileNotFoundError):
        sbpipe_cleanup.cleanup(tmp_path / "does_not_exist")


def test_cleanup_cli_success_and_failures(tmp_path: Path) -> None:
    runner = CliRunner()

    res_help = runner.invoke(sbpipe_cleanup.main, ["-h"])
    assert res_help.exit_code == 0
    assert "--root-dir" in res_help.output

    (tmp_path / "temp.pyc").write_bytes(b"pyc")
    res_ok = runner.invoke(sbpipe_cleanup.main, ["--root-dir", str(tmp_path)])
    assert res_ok.exit_code == 0
    assert not (tmp_path / "temp.pyc").exists()

    # Nonexistent root-dir
    res_missing = runner.invoke(sbpipe_cleanup.main, ["--root-dir", str(tmp_path / "nope")])
    assert res_missing.exit_code == 2

    # Unknown option
    res_unknown = runner.invoke(sbpipe_cleanup.main, ["--not-an-option"])
    assert res_unknown.exit_code == 2
