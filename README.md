# Проверка токсичности комментариев

Сервис определяет токсичность русскоязычных текстов. Модель cointegrated/rubert-tiny-toxicity с Hugging Face, API на FastAPI, интерфейс на Streamlit.

Модель multilabel, метки: non-toxic, insult, obscenity, threat, dangerous. Оценка токсичности считается как 1 - p(non-toxic) × (1 - p(dangerous)), порог 0.5.

## Файлы

```
model.py                     загрузка модели и функция predict
main.py                      API на FastAPI
streamlit_app.py             веб-интерфейс
tests/test_model.py          тесты модели
tests/test_api.py            тесты API
tests/test_streamlit_app.py  тесты веб-интерфейса
requirements.txt             зависимости сервиса
requirements-dev.txt         зависимости для тестов и линтера
Dockerfile                   образ API
Dockerfile.streamlit         образ веб-интерфейса
.github/workflows/ci.yml     CI/CD
```

## API

GET / - приветствие, проверка что сервис запущен

GET /health - health-check, возвращает status ok

POST /predict/ - оценка токсичности. В теле JSON с полем text, длина от 1 до 2000 символов. В ответе поля text, toxicity, is_toxic, labels.

Запрос:

```bash
curl -X POST "http://localhost:8000/predict/" \
  -H "Content-Type: application/json" \
  -d '{"text": "Ты полный идиот, заткнись!"}'
```

Ответ:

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

Swagger: http://localhost:8000/docs

## Веб-интерфейс

Вводится комментарий, по кнопке Проверить показываются вердикт, оценка токсичности и вероятности по меткам.

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

uvicorn main:app --reload
streamlit run streamlit_app.py
```

API будет на http://localhost:8000, интерфейс на http://localhost:8501.

## Тесты

```bash
pytest -v
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
```

## Docker

```bash
docker build -f Dockerfile -t prakt-toxic-api .
docker run -p 8000:8000 prakt-toxic-api

docker build -f Dockerfile.streamlit -t prakt-toxic-web .
docker run -p 8501:8501 prakt-toxic-web
```

Готовые образы лежат в GHCR: ghcr.io/mdkrll/prakt-toxic-api:latest и ghcr.io/mdkrll/prakt-toxic-web:latest.

## CI/CD

Workflow лежит в .github/workflows/ci.yml, запускается на каждый push и pull_request.

**test** - установка зависимостей, flake8 и pytest.

**build-and-push** - сборка образов API и Web и пуш в GHCR. Работает только для main и только после успешных тестов.

**deploy** - вызов Render deploy hook. Нужны секреты RENDER_DEPLOY_HOOK_URL и RENDER_DEPLOY_HOOK_WEB_URL в настройках репозитория. Если секретов нет, шаг пропускается.

Чтобы подключить деплой, нужно создать в Render два Web Service с Runtime Docker из этого репозитория: для API указать Dockerfile и порт 8000, для Web указать Dockerfile.streamlit и порт 8501, затем добавить Deploy Hook каждого сервиса в секреты репозитория.

## Ссылки

https://huggingface.co/cointegrated/rubert-tiny-toxicity

https://fastapi.tiangolo.com/

https://streamlit.io/
