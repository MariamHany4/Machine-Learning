import os 
import chromadb
import google.generativeai as genai
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

from read_files import read_file
from chunk_text import chunking_text
from embed_and_store import embed_and_store
from ask_query import ask

load_dotenv()

PDF_PATH=os.get_env("PDF_PATH")
GOOGLE_API_KEY=os.get_env("GOOGLE_API_KEY")
CHROMA_PATH=os.get_env("CHROMA_PATH")
COLLECTION_NAME=os.get_env("COLLECTION_NAME","asu-bylaw")
CHUNK_SIZE=int(os.get_env("CHUNK_SIZE",500))
CHUNK_OVERLAP=int(os.get_env("CHUNK_OVERLAP",80))
LLM_TEMPERATURE=float(os.get_env("LLM_TEMPERATURE",0.3))
EMBEDDING_MODEL=os.get_env("EMBEDDING_MODEL","sentence-transformers/all-MiniLM-L6-v2")
LLM=os.get_env("LLM","gemini-3.5-flash-latest")

os.makedirs(CHROMA_PATH,exist_ok=True)

if not (PDF_PATH or GOOGLE_API_KEY or CHROMA_PATH):
    raise ValueError("Missing required environment variables")

chroma_client=chromadb.PersistentClient(path=CHROMA_PATH)
collection=chroma_client.get_or_create_collection(name=COLLECTION_NAME)
embed_model=SentenceTransformer(EMBEDDING_MODEL)
llm=genai.GenertiveModel(LLM)

if __name__=="__main__":
    text=read_file(PDF_PATH)
    chunks=chunking_text(text,CHUNK_SIZE,CHUNK_OVERLAP)
    embeddings=embed_and_store(chunks,EMBEDDING_MODEL,collection)
    query=input("Ask Question: ")
    ask(query,embed_model,collection,llm,LLM_TEMPERATURE,3)