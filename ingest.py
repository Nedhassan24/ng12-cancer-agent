import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

PDF_PATH = "data/NG12.pdf"
DB_PATH = "vector_store"

def ingest_data():
    if not os.environ.get("GOOGLE_API_KEY"):
        raise ValueError("GOOGLE_API_KEY not found in .env file")

    if not os.path.exists(PDF_PATH):
        raise FileNotFoundError(f"Please download NG12.pdf and place it in {PDF_PATH}")

    print("1. Loading PDF...")
    loader = PyPDFLoader(PDF_PATH)
    docs = loader.load()

    print("2. Splitting Text...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        add_start_index=True
    )
    splits = text_splitter.split_documents(docs)

    for i, doc in enumerate(splits):
        doc.metadata["chunk_id"] = f"ng12_{i}"
        doc.metadata["source"] = "NG12 Guidelines"
             
        current_page = doc.metadata.get("page", 0)
        doc.metadata["page"] = current_page + 1  

    print(f"   Created {len(splits)} chunks.")

    print("3. Creating Embeddings & Vector Store (Chroma)...")
   
    embedding = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    
    vectorstore = Chroma.from_documents(
        documents=splits,
        embedding=embedding,
        persist_directory=DB_PATH
    )
    
    print(f"Success! Vector store saved to '{DB_PATH}'")

if __name__ == "__main__":
    ingest_data()