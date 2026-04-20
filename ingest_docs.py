import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv

# Load environment variables (like GOOGLE_API_KEY if we were using Gemini for embeddings)
load_dotenv()

def ingest_docs():
    """
    Reads markdown documentation, chunks it, and creates a local FAISS vector store.
    This process is 'Production-Ready' because it uses a persistent storage format 
    and handles chunking to ensure the LLM receives manageable context.
    """
    
    print("🚀 Starting documentation ingestion...")
    
    # 1. Load documents from the data/docs directory
    # Using DirectoryLoader to find all .md files
    loader = DirectoryLoader(
        './data/docs', 
        glob="**/*.md", 
        loader_cls=TextLoader
    )
    
    print("📖 Loading documents...")
    docs = loader.load()
    print(f"✅ Loaded {len(docs)} documents.")

    # 2. Split documents into chunks
    # We use RecursiveCharacterTextSplitter which tries to keep paragraphs together.
    # Chunk size of 1000 and overlap of 200 is standard for RAG.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(docs)
    print(f"✂️ Split into {len(chunks)} chunks.")

    # 3. Create Embeddings
    # We use 'all-MiniLM-L6-v2' which is free, fast, and runs locally on your CPU.
    # This aligns with the "minimal/no cost" requirement.
    print("🧠 Generating embeddings (local)...")
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

    # 4. Create and Save Vector Store (FAISS)
    # FAISS is an open-source library for efficient similarity search.
    print("💾 Creating FAISS vector store...")
    vector_store = FAISS.from_documents(chunks, embeddings)
    
    # Save the index locally to disk
    vectorstore_path = "./data/vectorstore"
    vector_store.save_local(vectorstore_path)
    
    print(f"✅ Ingestion complete! Vector store saved to {vectorstore_path}")

if __name__ == "__main__":
    ingest_docs()
