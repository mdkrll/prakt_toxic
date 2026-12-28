"""Классификация токсичности русскоязычных текстов.

Модель: cointegrated/rubert-tiny-toxicity (Hugging Face, лицензия MIT).
Multilabel-классификация: non-toxic, insult, obscenity, threat, dangerous.
"""
from functools import lru_cache

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

MODEL_NAME = "cointegrated/rubert-tiny-toxicity"

# Порог, начиная с которого текст считается токсичным.
TOXIC_THRESHOLD = 0.5


@lru_cache(maxsize=1)
def load_model():
    """Загружает токенизатор и модель один раз (результат кэшируется)."""
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
    model.eval()
    return tokenizer, model


def get_labels() -> list:
    """Возвращает названия меток модели в порядке её выхода."""
    _, model = load_model()
    id2label = model.config.id2label
    return [id2label[i] for i in range(len(id2label))]


def predict_proba(text: str) -> dict:
    """Возвращает вероятности каждой метки токсичности для текста."""
    tokenizer, model = load_model()
    with torch.no_grad():
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)
        proba = torch.sigmoid(model(**inputs).logits)[0].cpu().tolist()
    id2label = model.config.id2label
    return {id2label[i]: round(float(p), 4) for i, p in enumerate(proba)}


def toxicity_score(proba: dict) -> float:
    """Агрегированная оценка токсичности (формула из карточки модели)."""
    non_toxic = proba.get("non-toxic", 0.0)
    dangerous = proba.get("dangerous", 0.0)
    return round(1 - non_toxic * (1 - dangerous), 4)


def predict(text: str) -> dict:
    """Полный результат: вероятности меток, агрегированная токсичность, флаг."""
    proba = predict_proba(text)
    score = toxicity_score(proba)
    return {
        "text": text,
        "toxicity": score,
        "is_toxic": score >= TOXIC_THRESHOLD,
        "labels": proba,
    }
