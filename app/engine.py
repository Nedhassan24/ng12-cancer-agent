import os
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

DB_PATH = "vector_store"

def get_retriever(k=5):
    if not os.environ.get("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY missing")
        
    embedding = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    vectorstore = Chroma(persist_directory=DB_PATH, embedding_function=embedding)
    return vectorstore.as_retriever(search_kwargs={"k": k})

def retrieve_context(query: str, k: int = 5):
    retriever = get_retriever(k)
    docs = retriever.invoke(query)
    return docs