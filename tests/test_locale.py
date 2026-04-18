"""Tests for payup.locale."""

from __future__ import annotations

from payup.locale import available_languages, get_labels


class TestLocale:
    def test_english_labels(self):
        labels = get_labels("en")
        assert labels["invoice"] == "INVOICE"
        assert labels["total"] == "Total"
        assert labels["thank_you"] == "Thank you for your business!"

    def test_japanese_labels(self):
        labels = get_labels("ja")
        assert labels["invoice"] == "\u8acb\u6c42\u66f8"
        assert labels["total"] == "\u5408\u8a08"
        assert labels["subtotal"] == "\u5c0f\u8a08"

    def test_unknown_falls_back_to_english(self):
        labels = get_labels("fr")
        assert labels["invoice"] == "INVOICE"

    def test_available_languages(self):
        langs = available_languages()
        assert "en" in langs
        assert "ja" in langs

    def test_all_labels_present(self):
        en = get_labels("en")
        ja = get_labels("ja")
        assert set(en.keys()) == set(ja.keys())
