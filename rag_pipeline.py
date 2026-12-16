import os

from typing import List

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from starlette.datastructures import UploadFile

# --------  SETTINGS --------

LLM_MODEL = "llama3.2:3b"
EMBEDDING_MODEL = "nomic-embed-text"
CHROMA_PATH = "./chroma_db"

# ---------------------------

def get_embedding():
    """Return model for creating the embedding."""
    return OllamaEmbeddings(model=EMBEDDING_MODEL)

def get_llm():
    """Return a language model."""
    return ChatOllama(model=LLM_MODEL, temperature=0.1)

# ------- PDF processing and creation of a vector database --------

def process_resume(uploaded_file) -> Chroma:
    """Loads a PDF, splits it into chunks, and stores the embeddings in ChromaDB."""
    with open("temp_resume.pdf", "wb") as f:
        f.write(uploaded_file.getbuffer())

    loader = PyPDFLoader("temp_resume.pdf")
    documents = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)

    embeddings = get_embedding()
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embeddings=embeddings,
        persist_directory=CHROMA_PATH,
    )

    os.remove("temp_resume.pdf")
    return vectorstore

# ------- Create RAG-chain ---------

def create_rag_chain(vectorstore: Chroma):
    """Creates a chain for analyzing a resume in relation to a job vacancy."""
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    prompt_template = """
        Ты — опытный HR-специалист и карьерный консультант. 
        Проанализируй предоставленное резюме относительно целевой вакансии.

        **Контекст из резюме:**
        {context}

        **Текст вакансии:**
        {job_description}

        **Задача:**
        1.  Определи ключевые навыки и требования из вакансии.
        2.  Сравни их с содержанием резюме.
        3.  Укажи, каких навыков или ключевых слов не хватает в резюме.
        4.  Предложи конкретные улучшения для резюме, чтобы оно лучше соответствовало вакансии.
        5.  Дай общую оценку соответствия (в процентах).

        **Твой анализ:**
        """
    prompt = ChatPromptTemplate.from_template(prompt_template)

    rag_chain = (
            {"context": retriever, "job_description": RunnablePassthrough()}
            | prompt
            | get_llm()
            | StrOutputParser()
    )
    return rag_chain

