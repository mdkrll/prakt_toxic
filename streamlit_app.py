"""Streamlit-приложение: проверка комментария на токсичность."""
import streamlit as st

from model import MODEL_NAME, predict

st.set_page_config(page_title="Модерация комментариев", page_icon="🛡️")

st.title("🛡️ Модерация комментариев")
st.write(
    "Сервис определяет токсичность русскоязычных текстов с помощью "
    f"предобученной модели `{MODEL_NAME}` (Hugging Face)."
)

text = st.text_area(
    "Введите комментарий для проверки",
    height=140,
    placeholder="Например: Спасибо, очень полезная статья!",
)

if st.button("Проверить"):
    if not text.strip():
        st.warning("Введите текст для проверки")
    else:
        with st.spinner("Анализируем текст..."):
            result = predict(text)

        score = result["toxicity"]
        if result["is_toxic"]:
            st.error(f"Токсичность: {score:.2%} — комментарий требует модерации")
        else:
            st.success(f"Токсичность: {score:.2%} — комментарий безопасен")

        st.subheader("Вероятности по меткам")
        for label, proba in result["labels"].items():
            st.progress(min(max(proba, 0.0), 1.0), text=f"{label}: {proba:.2%}")
