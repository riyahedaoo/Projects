from langchain.text_splitter import RecursiveCharacterTextSplitter
import tiktoken
import openai
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
import os 
import warnings
from book_notes import book_notes

warnings.filterwarnings("ignore")

api_key = os.getenv("OPENAI_API_KEY")
warnings.filterwarnings("ignore")

client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

embedding_model = OpenAIEmbeddings() 


text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,  # Tune based on model (for GPT-4, 800-1200 is good)
    chunk_overlap=100,  # To preserve context between chunks
)

chunks = text_splitter.split_text(book_notes)
vectorstore = FAISS.from_texts(chunks, embedding_model)
retriever = vectorstore.as_retriever()
