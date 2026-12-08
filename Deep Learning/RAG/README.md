# ASU Compass 🎓
### Academic ByLaw Assistant – Faculty of Engineering, Ain Shams University

ASU Compass is a Retrieval-Augmented Generation (RAG) application designed to help Faculty of Engineering students at Ain Shams University access and understand their academic ByLaw.

Instead of manually searching through a lengthy PDF document, students can ask questions in natural language and receive answers based on the retrieved ByLaw content.

## Features

- **PDF-based Knowledge Base:** Extracts and processes the Faculty of Engineering ByLaw.
- **Semantic Search:** Uses sentence embeddings to retrieve relevant passages based on the meaning of the question.
- **AI-Powered Answers:** Uses Google Gemini to generate clear and context-aware responses.
- **Persistent Vector Database:** Stores document embeddings using ChromaDB to avoid reprocessing the PDF on every run.
- **Interactive Chat Interface:** Provides a conversational interface with chat history.
- **Suggested Questions:** Offers common academic questions to help users get started.
- **Configurable Retrieval:** Allows users to adjust the number of retrieved passages and response creativity.
- **English and Arabic Queries:** Supports asking questions in both languages.

## Technologies Used

- Python
- Streamlit
- ChromaDB
- Sentence Transformers
- Google Gemini API
- PyPDF
- python-dotenv

## RAG Pipeline

The application follows a Retrieval-Augmented Generation workflow:

1. **Document Loading:** Reads the Faculty of Engineering ByLaw PDF using PyPDF.
2. **Text Chunking:** Splits the extracted text into smaller, overlapping chunks.
3. **Embedding Generation:** Converts document chunks into vector representations using `sentence-transformers/all-MiniLM-L6-v2`.
4. **Vector Storage:** Stores document chunks and their embeddings in ChromaDB.
5. **Semantic Retrieval:** Converts the user's question into an embedding and retrieves the most relevant passages.
6. **Answer Generation:** Passes the retrieved context and user question to Google Gemini to generate an answer grounded in the ByLaw.

## Project Structure

```text
ASU-Compass/
│
├── app.py                 # Main Streamlit application
├── read_files.py          # PDF text extraction
├── chunk_text.py          # Text chunking
├── embed_and_store.py     # Embedding generation and storage
├── ask_query.py           # Retrieval and answer generation
│
├── 2018-Bylaw-English.pdf # Faculty of Engineering ByLaw PDF
│
├── chroma_db/             # Persistent ChromaDB storage
│
├── .env                   # Environment variables
├── .gitignore
└── requirements.txt
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/MariamHany4Machine-Learning/RAG.git
cd RAG
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
PDF_PATH=data/bylaw.pdf
GOOGLE_API_KEY=your_google_api_key

CHROMA_PATH=chroma_db
COLLECTION_NAME=asu-bylaw

CHUNK_SIZE=500
CHUNK_OVERLAP=80

LLM_TEMPERATURE=0.3
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM=gemini-2.5-flash
```

Replace `your_google_api_key` with your Google Gemini API key.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit in your browser.

## Configuration

The application supports the following configurable parameters:

| Parameter | Default | Description |
|---|---|---|
| `CHUNK_SIZE` | 500 | Number of characters per chunk |
| `CHUNK_OVERLAP` | 80 | Overlapping characters between chunks |
| `COLLECTION_NAME` | asu-bylaw | ChromaDB collection name |
| `LLM_TEMPERATURE` | 0.3 | Gemini response creativity |
| `EMBEDDING_MODEL` | all-MiniLM-L6-v2 | Sentence embedding model |
| `LLM` | gemini-2.5-flash | Gemini generation model |

## Notes

- The PDF is processed and indexed only when the ChromaDB collection is empty.
- Subsequent application runs reuse the existing vector database.
- To rebuild the knowledge base after changing the PDF or chunking configuration, recreate the ChromaDB collection.
- A valid Google Gemini API key is required to generate answers.

## Future Improvements

- Improve retrieval accuracy through chunking and retrieval optimization.
- Add source references to answers so students can locate the relevant ByLaw sections.
- Introduce hybrid search combining semantic and keyword retrieval.
- Improve support for complex academic questions requiring information from multiple sections.

---

**ASU Compass**  
*Making academic regulations easier to understand.*