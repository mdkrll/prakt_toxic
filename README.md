# Сервис модерации комментариев — анализ токсичности русскоязычных текстов

[![CI/CD](https://github.com/mdkrll/prakt_toxic/actions/workflows/ci.yml/badge.svg)](https://github.com/mdkrll/prakt_toxic/actions/workflows/ci.yml)

Учебный проект по дисциплине DevOps: предобученная модель машинного обучения
развёрнута в облаке и доступна по сети через **API** (FastAPI) и **Web**
(Streamlit).

- **Модель:** [`cointegrated/rubert-tiny-toxicity`](https://huggingface.co/cointegrated/rubert-tiny-toxicity)
  (Hugging Face, лицензия MIT, 11.8M параметров, работает на CPU).
- **Задача:** multilabel-классификация токсичности коротких русскоязычных
  текстов (комментариев в соцсетях).
- **Метки:** `non-toxic`, `insult`, `obscenity`, `threat`, `dangerous`.
- **Агрегированная токсичность:** `1 − p(non-toxic) · (1 − p(dangerous))`
  (формула из карточки модели), порог `0.5`.

Собственная модель не обучается — используется предобученная модель с Hugging Face.

## Структура репозитория

```
.
├── model.py                   # загрузка модели и функция predict()
├── main.py                    # API на FastAPI
├── streamlit_app.py           # Web-интерфейс на Streamlit
├── tests/
│   ├── test_model.py          # тесты модели
│   ├── test_api.py            # тесты API (fastapi.testclient)
│   └── test_streamlit_app.py  # тесты Web (streamlit.testing.v1.AppTest)
├── requirements.txt           # зависимости приложения
├── requirements-dev.txt       # + pytest, flake8
├── Dockerfile                 # образ API
├── Dockerfile.streamlit       # образ Web
├── conftest.py                # добавляет корень проекта в sys.path для pytest
└── .github/workflows/ci.yml   # CI/CD: тесты → сборка образов → деплой
```

## API (FastAPI)

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/` | Приветствие, проверка доступности |
| `GET` | `/health` | Health-check для облачной платформы |
| `POST` | `/predict/` | Оценка токсичности текста |

Пример запроса:

```bash
curl -X POST "http://localhost:8000/predict/" \
  -H "Content-Type: application/json" \
  -d '{"text": "Ты полный идиот, заткнись!"}'
```

Пример ответа:

```json
{
  "text": "Ты полный идиот, заткнись!",
  "toxicity": 0.9996,
  "is_toxic": true,
  "labels": {
    "non-toxic": 0.0028,
    "insult": 0.9959,
    "obscenity": 0.0013,
    "threat": 0.003,
    "dangerous": 0.8426
  }
}
```

Swagger UI: `http://localhost:8000/docs`.

## Web-интерфейс (Streamlit)

Пользователь вводит комментарий, нажимает «Проверить» и получает вердикт
(токсичен / безопасен), агрегированную оценку токсичности и вероятности
каждой метки.

## Запуск локально

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements-dev.txt

# API
uvicorn main:app --reload

# Web (в отдельном терминале)
streamlit run streamlit_app.py
```

## Тесты

```bash
pytest -v
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
```

## Docker

```bash
# API
docker build -f Dockerfile -t prakt-toxic-api .
docker run -p 8000:8000 prakt-toxic-api

# Web
docker build -f Dockerfile.streamlit -t prakt-toxic-web .
docker run -p 8501:8501 prakt-toxic-web
```

Образы также автоматически собираются и публикуются в GitHub Container Registry:
`ghcr.io/mdkrll/prakt-toxic-api:latest` и `ghcr.io/mdkrll/prakt-toxic-web:latest`.

## CI/CD (GitHub Actions)

Workflow `.github/workflows/ci.yml` запускается при **каждом `push`** в репозиторий
и при `pull_request`; сборка образов и деплой выполняются только для ветки `main`:

1. **`test`** — установка зависимостей (Python 3.11, CPU-сборка PyTorch), линтер
   `flake8`, тесты `pytest` (модель Hugging Face кэшируется между запусками).
   Запускается на каждый `push` в любую ветку и на `pull_request`.
2. **`build-and-push`** (`needs: test`, только `main`) — сборка Docker-образов API и Web и
   публикация в GHCR. Выполняется только при успешных тестах в ветке `main`.
3. **`deploy`** (`needs: build-and-push`, только для `main`) — автоматическое
   развёртывание в облаке через Deploy Hooks сервиса
   [Render.com](https://render.com):
   - `RENDER_DEPLOY_HOOK_URL` — Web-сервис API,
   - `RENDER_DEPLOY_HOOK_WEB_URL` — Web-сервис Streamlit.

   Если секреты не заданы, шаг пропускается (сборка не падает).

### Настройка деплоя в Render

1. Создайте два Web Service (Runtime: Docker) из этого репозитория:
   - API: Dockerfile `Dockerfile`, порт 8000;
   - Web: Dockerfile `Dockerfile.streamlit`, порт 8501.
2. В настройках каждого сервиса скопируйте **Deploy Hook**.
3. В GitHub → Settings → Secrets and variables → Actions добавьте секреты
   `RENDER_DEPLOY_HOOK_URL` и `RENDER_DEPLOY_HOOK_WEB_URL`.

Теперь каждый push в `main` с успешными тестами автоматически переразвёртывает
приложение в облаке.

## Команда

| Участник | Роль |
|----------|------|
| mdkrll | разработка, CI/CD, деплой |

## Источники

- [cointegrated/rubert-tiny-toxicity](https://huggingface.co/cointegrated/rubert-tiny-toxicity)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://streamlit.io/)
