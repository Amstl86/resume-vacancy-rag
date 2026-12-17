import streamlit as st
from rag_pipeline import process_resume, create_rag_chain

st.set_page_config(page_title="AI-ассистент по резюме", layout="wide")

st.title("📄 AI-Ассистент по улучшению резюме")
st.caption("Загрузите резюме и вакансию, чтобы получить анализ и рекомендации.")

# Боковая панель для загрузки файлов
with st.sidebar:
    st.header("Загрузка данных")
    resume_file = st.file_uploader("Загрузите ваше резюме (PDF)", type=["pdf"])
    job_description_text = st.text_area("Вставьте текст вакансии", height=300)

    analyze_button = st.button("Анализировать", type="primary", use_container_width=True)

if analyze_button:
    if resume_file is not None and job_description_text:
        with st.spinner("Обрабатываю резюме и строю векторную базу..."):
            vectorstore = process_resume(resume_file)

            rag_chain = create_rag_chain(vectorstore)

        with st.spinner("Анализирую соответствие вакансии..."):
            result = rag_chain.invoke(job_description_text)

        st.subheader("📊 Результат анализа")
        st.markdown(result)

    elif resume_file is None:
        st.warning("Пожалуйста, загрузите PDF-файл с резюме.")
    else:
        st.warning("Пожалуйста, вставьте текст вакансии.")

