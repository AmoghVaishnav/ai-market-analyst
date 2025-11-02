"""
Setup script to initialize the AI Market Analyst system.
"""
import os
from vector_store import VectorStoreManager


def setup_system():
    """Initialize the system with document ingestion."""
    print("================================")
    print("Setting up AI Market Analyst...")
    print("================================")

    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Check if document exists
    doc_path = "data/innovate_inc_report.txt"
    if not os.path.exists(doc_path):
        print("================================")
        print("Document not found. Please create data/innovate_inc_report.txt")
        print("================================")
        return
    
    # Read document
    print("================================")
    print("Reading document...")
    print("================================")
    with open(doc_path, "r") as f:
        document_text = f.read()
    
    # Initialize vector store manager
    print("================================")
    print("Initializing vector store manager...")
    print("================================")
    vector_manager = VectorStoreManager()
    
    # Chunk document
    print("================================")
    print(f"Chunking document (size: {len(document_text)} chars)...")
    print("================================")
    chunks = vector_manager.chunk_document(document_text)
    print(f"   Created {len(chunks)} chunks")
    
    # Create vector store
    print("================================")
    print("Creating vector store...")
    print("================================")
    vectorstore = vector_manager.create_vector_store(chunks)
    print(f"  Vector store created at: {vectorstore}")
    print("================================")
    
    print("Setup complete!")
    print("\nNext steps:")
    print("1. Start the API: python api.py")
    print("2. In another terminal, start the UI: streamlit run streamlit_app.py")


if __name__ == "__main__":
    setup_system()