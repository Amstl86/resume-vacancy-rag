# Resume–Vacancy RAG

Локальный AI-помощник для анализа резюме относительно конкретной вакансии.
Приложение загружает PDF-резюме, извлекает текст, строит семантический индекс в
ChromaDB и формирует рекомендации с помощью RAG (Retrieval-Augmented Generation).

<div align="center">

**Загрузка резюме → поиск релевантных фрагментов → анализ через Ollama**

</div>

## Возможности

- загрузка резюме в формате PDF;
- вставка текста вакансии в боковой панели;
- поиск наиболее релевантных фрагментов резюме;
- анализ совпадений навыков и требований;
- рекомендации по улучшению резюме;
- примерная оценка соответствия вакансии в процентах;
- полностью локальная обработка резюме с Ollama и ChromaDB.

## Как это работает

```text
PDF-резюме
    │
    ▼
PyPDFLoader ──► Разбивка текста ──► Ollama Embeddings
                                           │
                                           ▼
                                      ChromaDB
                                           │
Текст вакансии ──────────────────► Поиск топ-3 фрагментов
                                           │
                                           ▼
                  Prompt ──► ChatOllama llama3.2:3b ──► Отчет
```

Основной поток реализован в двух модулях:

| Модуль | Назначение |
| --- | --- |
| `app.py` | Streamlit-интерфейс, загрузка PDF и ввод текста вакансии |
| `rag_pipeline.py` | Извлечение текста, эмбеддинги, ChromaDB и RAG-цепочка |

## Технологический стек

- [Python](https://www.python.org/) и Streamlit;
- [LangChain](https://www.langchain.com/) для построения RAG-цепочки;
- [ChromaDB](https://www.trychroma.com/) для локального векторного поиска;
- [Ollama](https://ollama.com/) для LLM и генерации эмбеддингов;
- `llama3.2:3b` — модель для анализа;
- `nomic-embed-text` — модель для эмбеддингов;
- `PyPDF` — извлечение текста из резюме.

## Требования

- Windows, Linux или macOS;
- Python 3.10 или новее;
- установленный и запущенный [Ollama](https://ollama.com/download);
- не менее 8 ГБ оперативной памяти рекомендуется для моделей Ollama.

## Установка

### 1. Клонировать репозиторий

```powershell
git clone https://github.com/Amstl86/resume-vacancy-rag.git
cd resume-vacancy-rag
```

### 2. Создать виртуальное окружение

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```


### 3. Подготовить Ollama-модели

Запустите Ollama и загрузите модели, указанные в проекте:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
ollama serve
```

Обычно Ollama уже запускает локальный сервис автоматически. Дополнительная команда
`ollama serve` нужна, если сервис не запущен.

## Запуск

```powershell
streamlit run app.py
```

После запуска откройте адрес, который покажет Streamlit, обычно:

```text
http://localhost:8501
```

## Использование

1. В боковой панели загрузите PDF-файл резюме.
2. Вставьте полный текст целевой вакансии.
3. Нажмите **Анализировать**.
4. Получите отчет с ключевыми требованиями, пробелами в резюме и конкретными рекомендациями.

## Конфигурация

Параметры моделей и хранилища находятся в начале `rag_pipeline.py`:

```python
LLM_MODEL = "llama3.2:3b"
EMBEDDING_MODEL = "nomic-embed-text"
CHROMA_PATH = "./chroma_db"
```

Параметры разбиения текста и поиска можно изменить в тех же функциях:

```python
chunk_size = 500
chunk_overlap = 100
search_kwargs = {"k": 3}
```

Векторная база сохраняется локально в каталоге `chroma_db`.

## Структура проекта

```text
resume-vacancy-rag/
├── app.py              # Streamlit-приложение
├── rag_pipeline.py     # PDF-загрузка, эмбеддинги и RAG-цепочка
├── requirements.txt    # Python-зависимости
├── chroma_db/          # Локальная векторная база ChromaDB
└── README.md
```

## Ограничения

- качество анализа зависит от качества извлеченного PDF-текста;
- сканированные PDF без текстового слоя могут потребовать OCR;
- оценка соответствия является рекомендацией LLM и не является объективной метрикой;
- приложение использует локальные ресурсы компьютера;
- при повторной загрузке резюме векторная коллекция дополняется данными в ChromaDB.

## Решение проблем

### Ollama недоступна

Проверьте, запущена ли Ollama и доступны ли модели:

```powershell
ollama list
```

Если локальный сервис не отвечает, запустите:

```powershell
ollama serve
```

### Модели не найдены

Повторно загрузите обе модели:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

### Ошибка импорта пакета

Пересоздайте окружение и переустановите зависимости:

```powershell
deactivate
Remove-Item -Recurse -Force .venv
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```