#!/usr/bin/env python3
"""
Legal RAG Pipeline - Data Processing and Chunking
Processes Indian Kanoon JSON documents for embedding
"""

import json
import os
import re
from pathlib import Path
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from dataclasses import dataclass, asdict
import hashlib


@dataclass
class LegalChunk:
    """Represents a chunk of legal document with metadata"""
    chunk_id: str
    doc_id: str
    title: str
    court: str
    publish_date: str
    chunk_text: str
    chunk_index: int
    total_chunks: int
    section_type: str  # e.g., "Facts", "Judgment", "Issue"
    citations: List[str]
    file_path: str
    
    def to_dict(self):
        return asdict(self)


class LegalDocumentProcessor:
    """Process legal documents into chunks suitable for RAG"""
    
    def __init__(self, data_dir: str, max_chunk_size: int = 1000):
        self.data_dir = Path(data_dir)
        self.max_chunk_size = max_chunk_size
        self.processed_count = 0
        
    def load_json_files(self, limit: int = None) -> List[Path]:
        """Load all JSON files from data directory"""
        json_files = list(self.data_dir.rglob("*.json"))
        # Filter out table of contents files
        json_files = [f for f in json_files if 'toc' not in f.name.lower()]
        
        if limit:
            json_files = json_files[:limit]
            
        print(f"Found {len(json_files)} JSON files to process")
        return json_files
    
    def extract_text_from_html(self, html_content: str) -> Dict[str, Any]:
        """Extract structured text from HTML legal document"""
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Extract structured sections
        sections = []
        
        # Get all paragraphs with data-structure attributes
        for p in soup.find_all(attrs={"data-structure": True}):
            section_type = p.get('data-structure', 'General')
            text = p.get_text(strip=True)
            if text:
                sections.append({
                    'type': section_type,
                    'text': text
                })
        
        # If no structured sections found, extract all text
        if not sections:
            text = soup.get_text(separator=' ', strip=True)
            # Clean up whitespace
            text = re.sub(r'\s+', ' ', text)
            sections = [{'type': 'General', 'text': text}]
        
        return sections
    
    def extract_citations(self, doc_data: Dict) -> List[str]:
        """Extract citation information from document"""
        citations = []
        
        # From cites field
        if 'cites' in doc_data:
            for cite in doc_data['cites']:
                if 'title' in cite:
                    citations.append(cite['title'])
        
        # From HTML content
        if 'doc' in doc_data:
            soup = BeautifulSoup(doc_data['doc'], 'html.parser')
            for link in soup.find_all('a'):
                href = link.get('href', '')
                if '/doc/' in href:
                    title = link.get_text(strip=True)
                    if title and title not in citations:
                        citations.append(title)
        
        return citations[:10]  # Limit to top 10 citations
    
    def chunk_text(self, text: str, chunk_size: int = None) -> List[str]:
        """Split text into chunks at sentence boundaries"""
        if chunk_size is None:
            chunk_size = self.max_chunk_size
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            if current_length + sentence_length > chunk_size and current_chunk:
                # Save current chunk
                chunks.append(' '.join(current_chunk))
                current_chunk = [sentence]
                current_length = sentence_length
            else:
                current_chunk.append(sentence)
                current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks
    
    def generate_chunk_id(self, doc_id: str, chunk_index: int) -> str:
        """Generate unique ID for chunk"""
        content = f"{doc_id}_{chunk_index}"
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def process_document(self, file_path: Path) -> List[LegalChunk]:
        """Process a single JSON document into chunks"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                doc_data = json.load(f)
            
            # Extract metadata
            doc_id = str(doc_data.get('tid', 'unknown'))
            title = doc_data.get('title', 'Untitled')
            court = doc_data.get('docsource', 'Unknown Court')
            publish_date = doc_data.get('publishdate', 'Unknown')
            
            # Extract citations
            citations = self.extract_citations(doc_data)
            
            # Extract text sections
            sections = self.extract_text_from_html(doc_data.get('doc', ''))
            
            # Process each section into chunks
            all_chunks = []
            chunk_index = 0
            
            for section in sections:
                section_type = section['type']
                section_text = section['text']
                
                # Skip very short sections
                if len(section_text) < 50:
                    continue
                
                # Chunk the section
                text_chunks = self.chunk_text(section_text)
                
                for text_chunk in text_chunks:
                    chunk = LegalChunk(
                        chunk_id=self.generate_chunk_id(doc_id, chunk_index),
                        doc_id=doc_id,
                        title=title,
                        court=court,
                        publish_date=publish_date,
                        chunk_text=text_chunk,
                        chunk_index=chunk_index,
                        total_chunks=0,  # Will update later
                        section_type=section_type,
                        citations=citations,
                        file_path=str(file_path.relative_to(self.data_dir))
                    )
                    all_chunks.append(chunk)
                    chunk_index += 1
            
            # Update total chunks count
            for chunk in all_chunks:
                chunk.total_chunks = len(all_chunks)
            
            self.processed_count += 1
            if self.processed_count % 100 == 0:
                print(f"Processed {self.processed_count} documents...")
            
            return all_chunks
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return []
    
    def process_all_documents(self, limit: int = None) -> List[LegalChunk]:
        """Process all documents in the data directory"""
        print("Starting document processing...")
        json_files = self.load_json_files(limit)
        
        all_chunks = []
        for file_path in json_files:
            chunks = self.process_document(file_path)
            all_chunks.extend(chunks)
        
        print(f"\nProcessing complete!")
        print(f"Total documents processed: {self.processed_count}")
        print(f"Total chunks created: {len(all_chunks)}")
        
        return all_chunks
    
    def save_chunks(self, chunks: List[LegalChunk], output_file: str):
        """Save processed chunks to JSON file"""
        print(f"\nSaving chunks to {output_file}...")
        
        chunks_data = [chunk.to_dict() for chunk in chunks]
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(chunks_data, f, indent=2, ensure_ascii=False)
        
        print(f"Saved {len(chunks)} chunks")


if __name__ == "__main__":
    # Configuration
    DATA_DIR = "data/indian_kanoon_free_tier"
    OUTPUT_FILE = "processed_chunks.json"
    LIMIT = 500  # Process first 500 documents for testing (set to None for all)
    
    # Process documents
    processor = LegalDocumentProcessor(DATA_DIR, max_chunk_size=1000)
    chunks = processor.process_all_documents(limit=LIMIT)
    
    # Save processed chunks
    processor.save_chunks(chunks, OUTPUT_FILE)
    
    # Print sample chunk
    if chunks:
        print("\n" + "="*80)
        print("SAMPLE CHUNK:")
        print("="*80)
        sample = chunks[0]
        print(f"Document: {sample.title}")
        print(f"Court: {sample.court}")
        print(f"Date: {sample.publish_date}")
        print(f"Section: {sample.section_type}")
        print(f"Text: {sample.chunk_text[:300]}...")
        print(f"Citations: {sample.citations[:3]}")
