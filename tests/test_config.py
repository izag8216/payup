"""Tests for payup.config."""

from __future__ import annotations

from pathlib import Path

import pytest

from payup.config import load_config, sample_config, save_config
from payup.models import Address, AppConfig


class TestConfig:
    def test_load_creates_default(self, tmp_config_dir: Path):
        config = load_config()
        assert config.currency == "USD"
        assert config.language == "en"

    def test_save_and_reload(self, tmp_config_dir: Path):
        config = AppConfig(
            currency="JPY",
            currency_symbol="\u00a5",
            language="ja",
            sender=Address(name="Test Sender"),
            accent_color=(200, 50, 50),
        )
        save_config(config)
        loaded = load_config()
        assert loaded.currency == "JPY"
        assert loaded.language == "ja"
        assert loaded.sender is not None
        assert loaded.sender.name == "Test Sender"
        assert loaded.accent_color == (200, 50, 50)

    def test_sample_config(self):
        text = sample_config()
        assert "Your Name" in text
        assert "USD" in text
