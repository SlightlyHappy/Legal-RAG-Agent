# 🚀 Quick Start Guide - Legal RAG System

## One-Command Setup

```bash
# Install dependencies and run setup
pip install -r requirements.txt
python setup_and_run.py
```

That's it! The script will guide you through everything.

---

## Manual Setup (3 Steps)

### Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
```

### Step 2: Set API Key (1 minute)

Choose one:

**Option A: Anthropic Claude (Recommended)**
```bash
export ANTHROPIC_API_KEY='your-anthropic-api-key'
```

**Option B: OpenAI GPT-4**
```bash
export OPENAI_API_KEY='your-openai-api-key'
```

### Step 3: Process Data & Launch (20 minutes)

```bash
# Process documents (5-10 min)
python rag_pipeline.py

# Build vector index (10-15 min)
python vector_db.py

# Launch web interface
python legal_rag_app.py
```

Open browser to: **http://localhost:7860**

---

## 💬 Try These Questions

Once the interface is running, try:

1. ✅ **"When can an employee claim wrongful termination?"**
2. ✅ **"What are minimum wage requirements in India?"**
3. ✅ **"How is gratuity calculated?"**
4. ✅ **"What constitutes unfair labor practice?"**
5. ✅ **"Rights of contract laborers under Indian law?"**

---

## 🎯 What You'll Get

For each question, the system provides:

### 📋 Reasoning Process
```
1. Analyzed Industrial Disputes Act provisions...
2. Cross-referenced Supreme Court judgments...
3. Identified key legal principles...
```

### 💡 Answer
```
Under Indian law, wrongful termination occurs when...
[Detailed explanation with legal basis]

Confidence: High
```

### 📚 Citations
```
[1] State of Punjab vs. Labor Court (1990)
    Court: Supreme Court of India
    Relevance: 94%
    Key Point: Established principles for...

[2] Industrial Disputes Act, 1947
    Section: Termination procedures
    ...
```

### ⚠️ Limitations
```
• Based on cases up to 2025
• Specific to Indian jurisdiction
• Not a substitute for legal advice
```

---

## 📁 What Gets Created

After setup, you'll have:

```
LegalAI/
├── processed_chunks.json      # ~50MB - Processed documents
├── chroma_db/                 # ~500MB - Vector index
│   └── [database files]
└── [your source files]
```

---

## ⚡ Performance

| Task | Time | Notes |
|------|------|-------|
| First-time setup | 20 min | Includes model download |
| Subsequent startups | 10 sec | Just loads existing index |
| Query processing | 3-5 sec | Retrieval + LLM |
| Index rebuild | 15 min | Only if you add documents |

---

## 🔧 Troubleshooting

### "ModuleNotFoundError: No module named 'X'"
```bash
pip install -r requirements.txt
```

### "Vector database is empty"
```bash
# Run these in order:
python rag_pipeline.py
python vector_db.py
```

### "API key not found"
```bash
# Set your key first:
export ANTHROPIC_API_KEY='your-key'
# OR for Windows:
set ANTHROPIC_API_KEY=your-key
```

### "Out of memory"
Edit `rag_pipeline.py`, line 241:
```python
chunks = processor.process_all_documents(limit=200)  # Reduce from 500
```

---

## 🎓 How to Use

1. **Enter your API key** in the Configuration section
2. **Click "Initialize System"** - Wait for confirmation
3. **Type your question** in the text box
4. **Adjust settings** (optional):
   - Number of cases to retrieve (3-10)
   - Filter by court type
5. **Click "Search & Analyze"**
6. **View results** in tabs:
   - Answer, Reasoning, Citations, Limitations

---

## 📊 System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 4 GB | 8 GB |
| Storage | 2 GB | 5 GB |
| Internet | Required for API | Required for API |
| Python | 3.9+ | 3.10+ |

---

## 🔐 Privacy

- ✅ All data processing happens locally
- ✅ Vector embeddings stored on your machine
- ⚠️ User queries sent to LLM API (Anthropic/OpenAI)
- ✅ No query logging or tracking
- ✅ API keys never stored permanently

---

## 📞 Need Help?

1. Check [README.md](README.md) for detailed documentation
2. Review console output for error messages
3. Ensure all 3 setup steps completed successfully
4. Verify API key is set correctly

---

## 🎯 Next Steps

After setup:

1. **Explore the interface** - Try different question types
2. **Adjust retrieval** - Experiment with number of cases
3. **Filter by court** - Narrow results to specific courts
4. **Review citations** - Click through to see full context
5. **Check reasoning** - Understand how AI reached conclusions

---

**Happy researching! ⚖️**
