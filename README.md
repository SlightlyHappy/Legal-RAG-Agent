# ⚖️ Legal RAG System - Indian Labor Law Assistant

A Retrieval-Augmented Generation (RAG) system for Indian labor law that provides AI-powered legal analysis with citations and reasoning.

## � NEW: 100% Free Local Mode!

**No API keys required!** Run completely free on your computer using Ollama.

- ✅ Zero API costs
- ✅ Complete privacy - data never leaves your machine  
- ✅ No rate limits
- ✅ Works offline (after setup)

[**📖 See Local Setup Guide →**](LOCAL_SETUP.md)

## 🎯 Features

- **Intelligent Document Retrieval**: Semantic search across 4,900+ legal judgments
- **Step-by-Step Reasoning**: Shows AI's analysis process transparently
- **Legal Citations**: Provides relevant case references with metadata
- **Multi-LLM Support**: Works with Ollama (local), Anthropic Claude, or OpenAI GPT-4
- **Interactive Web Interface**: User-friendly Gradio interface
- **Domain Expertise**: Specialized in Indian labor law

## 📊 Data Coverage

- **Documents**: 4,908 court judgments (377 MB)
- **Acts Covered**:
  - Industrial Disputes Act 1947 (1,000 docs)
  - Minimum Wages Act 1948 (1,000 docs)
  - Payment of Wages Act 1936 (1,000 docs)
  - Trade Unions Act 1926 (998 docs)
  - Factories Act 1948 (910 docs)

## 🚀 Quick Start

### Prerequisites

- **Python 3.9+** (including Python 3.13)
- 8GB+ RAM (for embeddings)
- **EITHER:**
  - Ollama (free, local) - **Recommended!**
  - OR API key for Anthropic Claude / OpenAI GPT-4

### Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Choose your setup:

# OPTION A - Local (Free, Recommended):
# Install Ollama from https://ollama.ai/download
# Start Ollama: ollama serve
# No API key needed!

# OPTION B - Cloud (Requires API key):
export ANTHROPIC_API_KEY='your-anthropic-key'
# OR
export OPENAI_API_KEY='your-openai-key'
```

### Step-by-Step Setup

#### Step 1: Process Documents (5-10 minutes)

```bash
python rag_pipeline.py
```

This will:
- Load 4,908 JSON legal documents
- Extract and clean text from HTML
- Chunk documents intelligently (preserving context)
- Save processed chunks to `processed_chunks.json`

**Output**: ~3,000-5,000 chunks ready for embedding

#### Step 2: Build Vector Index (10-15 minutes)

```bash
python vector_db.py
```

This will:
- Generate embeddings for all chunks
- Create ChromaDB vector database
- Index documents for fast semantic search
- Save database to `./chroma_db/`

**Note**: First run downloads the embedding model (~80MB)

#### Step 3: Launch Web Interface

```bash
python legal_rag_app.py
```

The interface will open at: `http://localhost:7860`

## 💻 Usage

### Web Interface

1. **Choose Provider**: Select Ollama (local/free) or Cloud (Anthropic/OpenAI)
2. **Configure**:
   - For Ollama: Just click "Initialize System" (no key needed)
   - For Cloud: Enter your API key
3. **Ask Questions**: Type your legal query
4. **Get Results**:
   - **Answer Tab**: AI's response with confidence level
   - **Reasoning Tab**: Step-by-step analysis process
   - **Citations Tab**: Relevant cases with excerpts
   - **Limitations Tab**: Caveats and disclaimers

### Ollama Models (Local)

**Quick Start (Default):**
- `llama3.2:3b` - Fast, 2GB, good quality

**Better Quality:**
- `llama3.1:8b` - Recommended, 5GB, excellent
- `qwen2.5:7b` - Great for legal text, 5GB
- `mistral:7b` - Good balance, 4GB

**See [LOCAL_SETUP.md](LOCAL_SETUP.md) for complete guide**

### Sample Questions

```
- "When can an employee claim wrongful termination under Indian law?"
- "What are the legal requirements for paying minimum wages?"
- "How is gratuity calculated for employees?"
- "What constitutes unfair labor practice in India?"
- "What are the rights of contract laborers?"
- "How should workplace sexual harassment complaints be handled?"
```

### Python API

```python
from vector_db import LegalVectorDB
from legal_rag import LegalRAG

# Initialize
vector_db = LegalVectorDB()

# Option A: Local (Free)
rag = LegalRAG(vector_db, provider="ollama", model="llama3.1:8b")

# Option B: Cloud
rag = LegalRAG(vector_db, api_key="your-key", provider="anthropic")

# Query
response = rag.query("When can an employee claim wrongful termination?")

# Access results
print(response.answer)
print(response.reasoning_steps)
print(response.retrieved_contexts)
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Query                             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              1. Query Embedding                             │
│           (sentence-transformers)                           │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│         2. Semantic Search (ChromaDB)                       │
│         Retrieve Top-K Relevant Chunks                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│      3. Context Assembly + Prompt Building                  │
│      (Retrieved docs + metadata + citations)                │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│      4. LLM Reasoning (Claude/GPT-4)                        │
│      Generate answer with citations                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│      5. Response Parsing & Formatting                       │
│      Structure: Answer, Reasoning, Citations, Limitations   │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
LegalAI/
├── rag_pipeline.py          # Document processing & chunking
├── vector_db.py             # Vector database & embeddings
├── legal_rag.py             # RAG engine & LLM integration
├── legal_rag_app.py         # Gradio web interface
├── requirements.txt         # Python dependencies
├── README.md                # This file
│
├── data/                    # Source legal documents
│   └── indian_kanoon_free_tier/
│       ├── 01_industrial_disputes_act/
│       ├── 02_factories_act/
│       └── ...
│
├── processed_chunks.json    # Processed document chunks
└── chroma_db/               # Vector database (created on first run)
```

## 🔧 Configuration

### Chunking Parameters

Edit `rag_pipeline.py`:

```python
processor = LegalDocumentProcessor(
    DATA_DIR,
    max_chunk_size=1000  # Adjust chunk size (tokens)
)
```

### Retrieval Parameters

Edit `legal_rag.py` or use the web interface:

```python
response = rag.query(
    question="Your question",
    n_contexts=5,  # Number of documents to retrieve
    filters={'court': 'Supreme Court'}  # Optional filtering
)
```

### LLM Settings

Switch between providers:

```python
rag = LegalRAG(
    vector_db,
    api_key="your-key",
    provider="anthropic"  # or "openai"
)
```

## 🧪 Testing

Test individual components:

```bash
# Test document processing
python rag_pipeline.py

# Test vector database
python vector_db.py

# Test RAG system (requires API key)
python -c "
from vector_db import LegalVectorDB
from legal_rag import LegalRAG
import os

vdb = LegalVectorDB()
rag = LegalRAG(vdb, api_key=os.environ['ANTHROPIC_API_KEY'])
response = rag.query('What is wrongful termination?')
print(rag.format_response(response))
"
```

## 🎓 How It Works

### 1. Document Processing
- Loads JSON files from Indian Kanoon
- Extracts structured HTML content
- Identifies sections (Facts, Judgment, Issue, etc.)
- Chunks text while preserving semantic boundaries
- Extracts metadata (court, date, citations)

### 2. Vector Indexing
- Uses `sentence-transformers/all-MiniLM-L6-v2` for embeddings
- Creates 384-dimensional vectors for each chunk
- Stores in ChromaDB for fast similarity search
- Preserves metadata for filtering and citations

### 3. Query Processing
- Embeds user query using same model
- Performs cosine similarity search
- Retrieves top-K most relevant chunks
- Includes metadata and cross-references

### 4. LLM Reasoning
- Builds comprehensive prompt with retrieved contexts
- Instructs LLM to:
  - Analyze documents step-by-step
  - Cite specific cases
  - Acknowledge limitations
  - Provide confidence assessment
- Parses structured response

### 5. Response Presentation
- Displays reasoning process transparently
- Provides clickable citations with excerpts
- Shows confidence level
- Highlights limitations and caveats

## ⚠️ Limitations

1. **Domain Scope**: Only covers Indian labor law (not criminal, civil, etc.)
2. **Temporal Coverage**: ~75% documents pre-2020; limited recent cases
3. **Geographic**: Focused on select courts (Allahabad, Bombay, etc.)
4. **Not Legal Advice**: For research and educational purposes only
5. **AI Limitations**: May occasionally misinterpret complex legal nuances

## 🔐 Privacy & Security

- **Local Processing**: All embeddings and search happen locally
- **API Calls**: Only sends retrieved context to LLM (not entire database)
- **No Data Storage**: User queries are not logged or stored
- **API Key Security**: Keys stored in environment variables

## 📈 Performance

- **Index Size**: ~500MB (4,900 documents)
- **Query Time**: 2-5 seconds (retrieval + LLM)
- **Memory Usage**: ~2GB RAM during operation
- **Embedding Model**: 80MB download (one-time)

## 🤝 Contributing

This is a prototype system. Potential improvements:

- [ ] Add more legal domains (criminal, civil, constitutional)
- [ ] Implement query refinement and follow-up questions
- [ ] Add export functionality (PDF reports)
- [ ] Multi-language support (Hindi, regional languages)
- [ ] Fine-tune embeddings on legal text
- [ ] Add fact-checking and legal precedent analysis

## 📄 License

This project uses:
- Indian Kanoon public domain legal documents
- Open-source ML models and libraries
- Commercial LLM APIs (require user's own keys)

## 🙏 Acknowledgments

- **Indian Kanoon** for providing free access to legal documents
- **ChromaDB** for vector database
- **Sentence Transformers** for embeddings
- **Anthropic/OpenAI** for LLM capabilities
- **Gradio** for web interface

## 📞 Support

For issues or questions:
1. Check that all setup steps were completed
2. Verify API keys are set correctly
3. Ensure vector database has been built (`chroma_db/` folder exists)
4. Check console output for error messages

---

**Disclaimer**: This is an AI-powered research tool for educational purposes. It does not constitute legal advice. Always consult with a qualified legal professional for specific legal matters.
# Legal-RAG-Agent
