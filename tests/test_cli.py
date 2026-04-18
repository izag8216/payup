"""Tests for payup CLI commands."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from payup.cli import main


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


class TestInit:
    def test_init_creates_config(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["init"])
        assert result.exit_code == 0
        assert "Created config" in result.output

    def test_init_no_overwrite(self, runner: CliRunner, tmp_config_dir: Path):
        runner.invoke(main, ["init"])
        result = runner.invoke(main, ["init"])
        assert "already exists" in result.output

    def test_init_force(self, runner: CliRunner, tmp_config_dir: Path):
        runner.invoke(main, ["init"])
        result = runner.invoke(main, ["init", "--force"])
        assert result.exit_code == 0


class TestGenerate:
    def test_generate_from_json(self, runner: CliRunner, tmp_path: Path, tmp_config_dir: Path):
        inv_data = {
            "invoice_number": "INV-TEST",
            "date": "2026-04-18",
            "client": {"name": "Test Client"},
            "items": [{"description": "Dev work", "quantity": 1, "unit_price": 5000}],
        }
        inv_file = tmp_path / "test_inv.json"
        inv_file.write_text(json.dumps(inv_data), encoding="utf-8")
        out = tmp_path / "output.pdf"
        result = runner.invoke(main, ["generate", "--from", str(inv_file), "-o", str(out)])
        assert result.exit_code == 0
        assert out.exists()

    def test_generate_invalid_file(self, runner: CliRunner, tmp_path: Path, tmp_config_dir: Path):
        bad_file = tmp_path / "bad.json"
        bad_file.write_text("not valid json", encoding="utf-8")
        result = runner.invoke(main, ["generate", "--from", str(bad_file)])
        assert result.exit_code != 0


class TestList:
    def test_list_empty(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["list"])
        assert result.exit_code == 0
        assert "No invoices" in result.output

    def test_list_json_format(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["list", "--format", "json"])
        assert result.exit_code == 0


class TestTotal:
    def test_total_empty(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["total"])
        assert result.exit_code == 0
        assert "No invoices" in result.output


class TestClientCommands:
    def test_add_client(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["client", "add", "acme", "--name", "Acme Corp", "--email", "a@b.c"])
        assert result.exit_code == 0
        assert "added" in result.output

    def test_list_clients_empty(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["client", "list"])
        assert result.exit_code == 0
        assert "No clients" in result.output

    def test_add_and_list(self, runner: CliRunner, tmp_config_dir: Path):
        runner.invoke(main, ["client", "add", "acme", "--name", "Acme"])
        result = runner.invoke(main, ["client", "list"])
        assert "acme" in result.output
        assert "Acme" in result.output

    def test_remove_client(self, runner: CliRunner, tmp_config_dir: Path):
        runner.invoke(main, ["client", "add", "acme", "--name", "Acme"])
        result = runner.invoke(main, ["client", "remove", "acme"])
        assert result.exit_code == 0
        assert "removed" in result.output

    def test_remove_missing_client(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["client", "remove", "nope"])
        assert result.exit_code != 0


class TestConfig:
    def test_config_show(self, runner: CliRunner, tmp_config_dir: Path):
        result = runner.invoke(main, ["config"])
        assert result.exit_code == 0
        assert "Currency" in result.output
        assert "Language" in result.output


class TestVersion:
    def test_version(self, runner: CliRunner):
        result = runner.invoke(main, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output
