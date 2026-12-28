"""FastAPI-сервис проверки русскоязычных текстов на токсичность."""
from fastapi import FastAPI
from pydantic import BaseModel, Field

from model import predict

app = FastAPI(
    title="Сервис модерации комментариев",
    description=(
        "Определение токсичности русскоязычных текстов. "
        "Модель: cointegrated/rubert-tiny-toxicity (Hugging Face)."
    ),
    version="1.0.0",
)


class Item(BaseModel):
    """Текст, который нужно проверить на токсичность."""

    text: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Текст комментария для проверки",
        examples=["Спасибо за полезную статью!"],
    )


@app.get("/")
def root():
    """Проверка, что сервис запущен."""
    return {"message": "Сервис модерации комментариев: API для проверки текста на токсичность"}


@app.get("/health")
def health():
    """Эндпоинт для health-check облачной платформы."""
    return {"status": "ok"}


@app.post("/predict/")
def predict_endpoint(item: Item):
    """Возвращает оценку токсичности текста и вероятности по меткам."""
    return predict(item.text)
