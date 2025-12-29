# 🚀 Quick Reference - Local Mode

## One-Command Setup

```bash
# 1. Install Ollama
# Download from: https://ollama.ai/download

# 2. Start Ollama (keep terminal open)
ollama serve

# 3. In a new terminal, run the app
python legal_rag_app.py

# 4. Open browser
# http://localhost:7860
# Select "ollama" → Click "Initialize System" → Done!
```

## Common Commands

```bash
# List available models
ollama list

# Download a specific model
ollama pull llama3.1:8b

# Remove a model
ollama rm llama3.2:3b

# Check Ollama version
ollama --version

# See model info
ollama show llama3.1:8b
```

## Model Quick Guide

| Model | Size | RAM | Speed | Use Case |
|-------|------|-----|-------|----------|
| `llama3.2:3b` | 2GB | 4GB | ⚡⚡⚡ | Testing |
| `llama3.1:8b` | 5GB | 8GB | ⚡⚡ | **Recommended** |
| `qwen2.5:7b` | 5GB | 8GB | ⚡⚡ | Legal text |
| `mistral:7b` | 4GB | 8GB | ⚡⚡ | General |

## Troubleshooting

**"Connection refused"**
→ Start Ollama: `ollama serve`

**"Model not found"**
→ Download it: `ollama pull llama3.2:3b`

**"Too slow"**
→ Use smaller model: `llama3.2:3b`

**"Out of memory"**
→ Close other apps or use 3B model

## Features vs Cloud

|  | Local | Cloud |
|---|---|---|
| **Cost** | $0 | $20+/month |
| **Privacy** | 100% | Shared |
| **Speed** | 8-15s | 3-5s |
| **Limits** | None | Rate limited |
| **Quality** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## Tips

- Use 8B models for best balance
- Enable GPU if available (10x faster)
- Try `qwen2.5:7b` for legal queries
- Download models in advance
- Keep Ollama running in background

---

**Start free, upgrade to cloud only if needed!**
