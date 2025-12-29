#!/usr/bin/env python3
"""
Quick Setup and Test Script for Legal RAG System
Runs a complete end-to-end test with minimal configuration
"""

import os
import sys
from pathlib import Path


def print_banner(text):
    """Print a formatted banner"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")


def check_dependencies():
    """Check if required packages are installed"""
    print_banner("STEP 0: Checking Dependencies")
    
    required = [
        'beautifulsoup4',
        'chromadb',
        'sentence_transformers',
        'gradio',
        'anthropic',
        'openai'
    ]
    
    missing = []
    for package in required:
        try:
            __import__(package.replace('-', '_'))
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        print(f"\nInstall with: pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies installed!")
    return True


def check_data():
    """Check if data directory exists"""
    print_banner("Checking Data Directory")
    
    data_dir = Path("data/indian_kanoon_free_tier")
    
    if not data_dir.exists():
        print(f"❌ Data directory not found: {data_dir}")
        return False
    
    json_files = list(data_dir.rglob("*.json"))
    json_files = [f for f in json_files if 'toc' not in f.name.lower()]
    
    print(f"✓ Data directory found")
    print(f"✓ Found {len(json_files)} JSON documents")
    
    if len(json_files) < 100:
        print(f"\n⚠️  Warning: Only {len(json_files)} documents found. Expected 4,900+")
        print(f"   The system will work but with limited coverage.")
    
    return True


def run_pipeline():
    """Run document processing pipeline"""
    print_banner("STEP 1: Processing Documents")
    
    if Path("processed_chunks.json").exists():
        response = input("processed_chunks.json already exists. Reprocess? (y/N): ")
        if response.lower() != 'y':
            print("Skipping document processing...")
            return True
    
    print("Processing documents (this may take 5-10 minutes)...")
    print("Processing first 500 documents for quick demo...")
    
    try:
        from rag_pipeline import LegalDocumentProcessor
        
        processor = LegalDocumentProcessor("data/indian_kanoon_free_tier", max_chunk_size=1000)
        chunks = processor.process_all_documents(limit=500)
        processor.save_chunks(chunks, "processed_chunks.json")
        
        print(f"\n✅ Processed {len(chunks)} chunks from documents")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")
        return False


def build_index():
    """Build vector index"""
    print_banner("STEP 2: Building Vector Index")
    
    db_path = Path("./chroma_db")
    
    if db_path.exists():
        try:
            from vector_db import LegalVectorDB
            vector_db = LegalVectorDB(db_path="./chroma_db")
            count = vector_db.collection.count()
            
            if count > 0:
                print(f"Vector database already exists with {count} chunks")
                response = input("Rebuild index? (y/N): ")
                if response.lower() != 'y':
                    print("Using existing vector index...")
                    return True
        except:
            pass
    
    print("Building vector index (this may take 10-15 minutes)...")
    print("First run will download embedding model (~80MB)...")
    
    try:
        from vector_db import LegalVectorDB, load_chunks_from_file
        
        # Load chunks
        chunks = load_chunks_from_file("processed_chunks.json")
        
        # Initialize and build index
        vector_db = LegalVectorDB(db_path="./chroma_db", collection_name="legal_docs")
        
        if vector_db.collection.count() == 0:
            vector_db.add_chunks(chunks)
        
        # Test search
        print("\nTesting search functionality...")
        results = vector_db.search("wrongful termination", n_results=3)
        print(f"✓ Search working - found {len(results['documents'][0])} results")
        
        print(f"\n✅ Vector index ready with {vector_db.collection.count()} chunks")
        return True
        
    except Exception as e:
        print(f"\n❌ Error building index: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_api_key():
    """Check for API key"""
    print_banner("STEP 3: Checking API Configuration")
    
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")
    
    if anthropic_key:
        print("✓ Anthropic API key found in environment")
        return True, "anthropic"
    elif openai_key:
        print("✓ OpenAI API key found in environment")
        return True, "openai"
    else:
        print("⚠️  No API key found in environment variables")
        print("\nTo use the system, you need either:")
        print("  1. Anthropic API key: export ANTHROPIC_API_KEY='your-key'")
        print("  2. OpenAI API key: export OPENAI_API_KEY='your-key'")
        print("\nYou can still run the web interface and enter the key there.")
        return False, None


def run_test_query():
    """Run a test query"""
    print_banner("STEP 4: Testing RAG System")
    
    has_key, provider = check_api_key()
    
    if not has_key:
        print("Skipping test query (no API key found)")
        print("You can test via the web interface after entering your API key")
        return True
    
    print(f"Running test query with {provider}...")
    
    try:
        from vector_db import LegalVectorDB
        from legal_rag import LegalRAG
        
        # Initialize
        vector_db = LegalVectorDB()
        rag = LegalRAG(vector_db, provider=provider)
        
        # Test query
        test_question = "What constitutes wrongful termination under Indian law?"
        print(f"\nTest Question: {test_question}")
        print("Querying... (this may take 5-10 seconds)\n")
        
        response = rag.query(test_question, n_contexts=3)
        
        # Display results
        print("\n" + "-"*80)
        print("REASONING:")
        for i, step in enumerate(response.reasoning_steps[:2], 1):
            print(f"  {i}. {step[:100]}...")
        
        print("\nANSWER:")
        print(f"  {response.answer[:300]}...")
        
        print(f"\nCITATIONS: {len(response.retrieved_contexts)} cases")
        print(f"CONFIDENCE: {response.confidence}")
        
        print("\n✅ Test query successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False


def launch_interface():
    """Launch web interface"""
    print_banner("STEP 5: Launching Web Interface")
    
    print("Starting Gradio interface...")
    print("The interface will open at: http://localhost:7860")
    print("\nPress Ctrl+C to stop the server\n")
    
    try:
        import legal_rag_app
        demo = legal_rag_app.create_interface()
        demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
        
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    except Exception as e:
        print(f"\n❌ Error launching interface: {e}")
        return False
    
    return True


def main():
    """Main setup and test workflow"""
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║     LEGAL RAG SYSTEM - QUICK SETUP & TEST                     ║
    ║     Indian Labor Law Assistant                                 ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️  Please install dependencies first: pip install -r requirements.txt")
        return
    
    # Check data
    if not check_data():
        print("\n⚠️  Data directory not found. Please ensure data is in data/indian_kanoon_free_tier/")
        return
    
    # Run pipeline
    if not run_pipeline():
        print("\n⚠️  Document processing failed. Check errors above.")
        return
    
    # Build index
    if not build_index():
        print("\n⚠️  Index building failed. Check errors above.")
        return
    
    # Test query (optional)
    run_test_query()
    
    # Launch interface
    print_banner("Setup Complete!")
    print("All components are ready.")
    
    response = input("\nLaunch web interface now? (Y/n): ")
    if response.lower() != 'n':
        launch_interface()
    else:
        print("\nTo launch later, run: python legal_rag_app.py")
        print("\nSetup complete! ✅")


if __name__ == "__main__":
    main()
