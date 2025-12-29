#!/usr/bin/env python3
"""
Legal RAG System - Vector Database and Embeddings
Uses ChromaDB for local vector storage and sentence-transformers for embeddings
"""

import json
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import numpy as np
from tqdm import tqdm


class LegalVectorDB:
    """Manages vector database for legal document chunks"""
    
    def __init__(self, db_path: str = "./chroma_db", collection_name: str = "legal_docs"):
        """Initialize ChromaDB and embedding model"""
        print("Initializing Legal Vector Database...")
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection_name = collection_name
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"Loaded existing collection: {collection_name}")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Indian labor law legal documents"}
            )
            print(f"Created new collection: {collection_name}")
        
        # Initialize embedding model
        print("Loading embedding model (this may take a moment)...")
        self.embedder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        print("Embedding model loaded!")
        
    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts"""
        embeddings = self.embedder.encode(texts, show_progress_bar=True, batch_size=32)
        return embeddings
    
    def add_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 100):
        """Add document chunks to vector database"""
        print(f"\nAdding {len(chunks)} chunks to vector database...")
        
        # Process in batches
        for i in tqdm(range(0, len(chunks), batch_size), desc="Indexing chunks"):
            batch = chunks[i:i + batch_size]
            
            # Prepare batch data
            ids = [chunk['chunk_id'] for chunk in batch]
            texts = [chunk['chunk_text'] for chunk in batch]
            
            # Prepare metadata (ChromaDB doesn't support lists directly in metadata)
            metadatas = []
            for chunk in batch:
                metadata = {
                    'doc_id': chunk['doc_id'],
                    'title': chunk['title'][:500],  # Truncate long titles
                    'court': chunk['court'],
                    'publish_date': chunk['publish_date'],
                    'section_type': chunk['section_type'],
                    'chunk_index': chunk['chunk_index'],
                    'total_chunks': chunk['total_chunks'],
                    'file_path': chunk['file_path'],
                    'citations': ', '.join(chunk['citations'][:5])  # Store as string
                }
                metadatas.append(metadata)
            
            # Generate embeddings
            embeddings = self.embed_texts(texts)
            
            # Add to collection
            self.collection.add(
                ids=ids,
                embeddings=embeddings.tolist(),
                documents=texts,
                metadatas=metadatas
            )
        
        print(f"✓ Successfully indexed {len(chunks)} chunks")
        print(f"Total items in collection: {self.collection.count()}")
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Search for relevant legal documents"""
        # Generate query embedding
        query_embedding = self.embedder.encode([query])[0]
        
        # Build where clause for filters
        where_clause = None
        if filters:
            where_clause = {}
            if 'court' in filters:
                where_clause['court'] = filters['court']
            if 'section_type' in filters:
                where_clause['section_type'] = filters['section_type']
            if 'date_from' in filters:
                where_clause['publish_date'] = {"$gte": filters['date_from']}
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results,
            where=where_clause if where_clause else None
        )
        
        return results
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        count = self.collection.count()
        
        # Sample some documents to analyze
        if count > 0:
            sample = self.collection.get(limit=min(100, count))
            courts = set()
            sections = set()
            
            for metadata in sample['metadatas']:
                if 'court' in metadata:
                    courts.add(metadata['court'])
                if 'section_type' in metadata:
                    sections.add(metadata['section_type'])
            
            return {
                'total_chunks': count,
                'unique_courts': len(courts),
                'courts': list(courts),
                'section_types': list(sections)
            }
        
        return {'total_chunks': 0}


def load_chunks_from_file(file_path: str) -> List[Dict[str, Any]]:
    """Load processed chunks from JSON file"""
    print(f"Loading chunks from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
    print(f"Loaded {len(chunks)} chunks")
    return chunks


if __name__ == "__main__":
    # Configuration
    CHUNKS_FILE = "processed_chunks.json"
    DB_PATH = "./chroma_db"
    COLLECTION_NAME = "legal_docs"
    
    # Initialize vector database
    vector_db = LegalVectorDB(db_path=DB_PATH, collection_name=COLLECTION_NAME)
    
    # Check if collection is empty
    if vector_db.collection.count() == 0:
        # Load and index chunks
        chunks = load_chunks_from_file(CHUNKS_FILE)
        vector_db.add_chunks(chunks)
    else:
        print(f"Collection already contains {vector_db.collection.count()} chunks")
    
    # Display stats
    stats = vector_db.get_collection_stats()
    print("\n" + "="*80)
    print("VECTOR DATABASE STATISTICS")
    print("="*80)
    print(f"Total chunks indexed: {stats['total_chunks']}")
    print(f"Unique courts: {stats.get('unique_courts', 0)}")
    print(f"Section types: {', '.join(stats.get('section_types', []))}")
    
    # Test search
    print("\n" + "="*80)
    print("TEST SEARCH: 'wrongful termination of employee'")
    print("="*80)
    
    results = vector_db.search("wrongful termination of employee", n_results=3)
    
    for i, (doc, metadata, distance) in enumerate(zip(
        results['documents'][0],
        results['metadatas'][0],
        results['distances'][0]
    ), 1):
        print(f"\n--- Result {i} (Relevance: {1-distance:.3f}) ---")
        print(f"Title: {metadata['title'][:100]}...")
        print(f"Court: {metadata['court']}")
        print(f"Date: {metadata['publish_date']}")
        print(f"Section: {metadata['section_type']}")
        print(f"Text: {doc[:200]}...")
