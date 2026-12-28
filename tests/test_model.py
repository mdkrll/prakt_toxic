"""Тесты модуля model.py: загрузка модели и предсказания."""
from model import get_labels, predict, toxicity_score


def test_model_labels():
    labels = get_labels()
    assert "non-toxic" in labels
    assert "dangerous" in labels
    assert len(labels) == 5


def test_predict_structure():
    result = predict("Спасибо за полезную статью, всё понятно!")
    assert set(result) == {"text", "toxicity", "is_toxic", "labels"}
    assert 0.0 <= result["toxicity"] <= 1.0
    assert set(result["labels"]) == set(get_labels())


def test_predict_neutral_text_is_safe():
    result = predict("Спасибо за полезную статью, всё понятно!")
    assert result["is_toxic"] is False
    assert result["labels"]["non-toxic"] > 0.5


def test_predict_toxic_text_is_toxic():
    result = predict("Ты полный идиот, заткнись!")
    assert result["is_toxic"] is True


def test_toxicity_score_formula():
    proba = {
        "non-toxic": 0.9,
        "insult": 0.1,
        "obscenity": 0.05,
        "threat": 0.0,
        "dangerous": 0.2,
    }
    assert toxicity_score(proba) == round(1 - 0.9 * (1 - 0.2), 4)
