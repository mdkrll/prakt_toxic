"""Тесты Streamlit-приложения через streamlit.testing.v1.AppTest."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")


def test_app_renders():
    at = AppTest.from_file(APP_PATH, default_timeout=60)
    at.run()
    assert not at.exception
    assert at.title[0].value == "🛡️ Модерация комментариев"


def test_app_warning_on_empty_text():
    at = AppTest.from_file(APP_PATH, default_timeout=60)
    at.run()
    at.button[0].click().run()
    assert not at.exception
    assert len(at.warning) == 1


def test_app_predicts_toxicity():
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_area[0].input("Спасибо за полезную статью, всё понятно!")
    at.button[0].click().run()
    assert not at.exception
    assert len(at.success) == 1
