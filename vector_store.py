"""
Vector store management with support for local embeddings.
"""
import time
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
import config


class VectorStoreManager:
    """Manages vector store operations with local embeddings."""
    
    def __init__(self):
        """Initialize vector store manager with local embeddings."""
        self.embeddings = self._get_embeddings()
        
    def _get_embeddings(self):
        """Get local embedding model."""
        print(f"Loading embedding model: {config.EMBEDDING_MODEL}")
        return HuggingFaceEmbeddings(
            model_name=config.EMBEDDING_MODEL,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
    
    def chunk_document(self, text: str) -> List[Document]:
        """
        Chunk document with specified strategy.
        
        Design Decision:
        - Chunk size: 500 characters with 50 character overlap
        - Rationale: Balances context preservation with retrieval precision
        - Overlap ensures important information at chunk boundaries isn't lost
        """
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        chunks = text_splitter.create_documents([text])
        return chunks
    
    def create_vector_store(self, documents: List[Document]) -> Chroma:
        """Create and persist vector store."""
        print("Creating vector store with local embeddings...")
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=self.embeddings,
            collection_name=config.COLLECTION_NAME,
            persist_directory=config.VECTOR_DB_PATH
        )
        print(f"Vector store created at: {config.VECTOR_DB_PATH}")
        return vectorstore
    
    def load_vector_store(self) -> Chroma:
        """Load existing vector store."""
        vectorstore = Chroma(
            collection_name=config.COLLECTION_NAME,
            embedding_function=self.embeddings,
            persist_directory=config.VECTOR_DB_PATH
        )
        return vectorstore
    
    def search(self, vectorstore: Chroma, query: str, k: int = 3) -> tuple:
        """Search vector store and return top k results."""
        start_time = time.time()
        results = vectorstore.similarity_search(query, k=k)
        latency = time.time() - start_time
        return results, latency