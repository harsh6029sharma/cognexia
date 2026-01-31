from dotenv import load_dotenv
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from app.utils.rag_utils import clean_text
from langchain_google_genai import ChatGoogleGenerativeAI,GoogleGenerativeAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
import os

load_dotenv()
# persistent directory setup
DB_DIR = "./chroma_db"

embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

# model
llm = ChatGoogleGenerativeAI(
    model='gemini-3-flash-preview',
    temperature=0.3
)

async def 