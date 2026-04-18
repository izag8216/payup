"""Configuration management for payup."""

from __future__ import annotations

from pathlib import Path

import yaml

from payup.models import Address, AppConfig

DEFAULT_DIR = Path.home() / ".payup"
CONFIG_FILE = DEFAULT_DIR / "config.yml"


def ensure_dir() -> Path:
    """Ensure config directory exists and return its path."""
    DEFAULT_DIR.mkdir(parents=True, exist_ok=True)
    return DEFAULT_DIR


def load_config() -> AppConfig:
    """Load config from disk, creating defaults if missing."""
    ensure_dir()
    if CONFIG_FILE.exists():
        data = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {}
        if "accent_color" in data and isinstance(data["accent_color"], list):
            data["accent_color"] = tuple(data["accent_color"])
        if "sender" in data and isinstance(data["sender"], dict):
            data["sender"] = Address(**data["sender"])
        return AppConfig(**data)
    config = AppConfig()
    save_config(config)
    return config


def save_config(config: AppConfig) -> None:
    """Save config to disk."""
    ensure_dir()
    data = config.model_dump()
    if config.sender:
        data["sender"] = config.sender.model_dump()
    data["accent_color"] = list(data["accent_color"])
    CONFIG_FILE.write_text(
        yaml.dump(data, default_flow_style=False, allow_unicode=True),
        encoding="utf-8",
    )


def sample_config() -> str:
    """Return a sample config YAML for init command."""
    sample = AppConfig(
        sender=Address(
            name="Your Name",
            line1="123 Your Street",
            city="Your City",
            state="Your State",
            zip_code="12345",
            country="Your Country",
            email="you@example.com",
        ),
    )
    data = sample.model_dump()
    data["sender"] = sample.sender.model_dump()
    data["accent_color"] = list(data["accent_color"])
    return yaml.dump(data, default_flow_style=False, allow_unicode=True)
