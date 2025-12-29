# 🆓 Local Setup Guide - No API Keys Required!

Run the Legal RAG system **completely free** on your local machine using Ollama.

## Why Local?

✅ **100% Free** - No API costs  
✅ **Complete Privacy** - Data never leaves your machine  
✅ **No Rate Limits** - Query as much as you want  
✅ **Offline Capable** - Works without internet (after initial setup)  
✅ **No API Keys** - No registration required  

## Quick Start (5 minutes)

### Step 1: Install Ollama

**Windows/Mac/Linux:**
Visit https://ollama.ai/download and install for your OS.

**Verify Installation:**
```bash
ollama --version
```

### Step 2: Start Ollama Server

```bash
ollama serve
```

Keep this terminal window open. Ollama runs in the background.

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the System

```bash
# Process documents (one-time, 10 min)
python rag_pipeline.py

# Build vector index (one-time, 15 min)
python vector_db.py

# Launch web interface
python legal_rag_app.py
```

### Step 5: Use the Interface

1. Open browser to **http://localhost:7860**
2. Select **"ollama"** as provider
3. Leave model field empty (uses default: `llama3.2:3b`)
4. Click **"🚀 Initialize System"**
5. Wait for model download (first time only, ~2GB)
6. Start asking questions!

## Recommended Models

### For Fast Responses (Recommended for Testing)
```
llama3.2:3b        # 2GB - Quick, decent quality
```

### For Better Quality
```
llama3.1:8b        # 4.7GB - Much better reasoning
mistral:7b         # 4.1GB - Good balance
qwen2.5:7b         # 4.7GB - Excellent for legal text
gemma2:9b          # 5.4GB - Google's model, very good
```

### For Best Quality (If you have powerful hardware)
```
llama3.1:70b       # 40GB - Comparable to GPT-4
mixtral:8x7b       # 26GB - Mixture of experts
qwen2.5:32b        # 20GB - Excellent reasoning
```

## Changing Models

### In the Web Interface:
1. Enter model name in "Model Name" field: `llama3.1:8b`
2. Click "Initialize System"
3. Model will download if not available

### Via Command Line:
```bash
# Download a model
ollama pull llama3.1:8b

# List available models
ollama list

# Remove a model
ollama rm llama3.2:3b
```

## Performance Comparison

| Model | Size | RAM | Speed | Quality | Best For |
|-------|------|-----|-------|---------|----------|
| llama3.2:3b | 2GB | 4GB | ⚡⚡⚡ | ⭐⭐⭐ | Testing, quick answers |
| llama3.1:8b | 5GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐ | Production use |
| mistral:7b | 4GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐ | General purpose |
| qwen2.5:7b | 5GB | 8GB | ⚡⚡ | ⭐⭐⭐⭐⭐ | Legal/technical text |
| llama3.1:70b | 40GB | 64GB | ⚡ | ⭐⭐⭐⭐⭐ | Maximum quality |

## System Requirements

### Minimum (3B model):
- **RAM**: 4GB
- **Storage**: 5GB
- **CPU**: Any modern processor

### Recommended (8B model):
- **RAM**: 8GB
- **Storage**: 10GB
- **CPU**: Modern multi-core

### Optimal (70B model):
- **RAM**: 64GB
- **Storage**: 50GB
- **GPU**: NVIDIA with 24GB+ VRAM (optional but MUCH faster)

## Troubleshooting

### "Could not connect to Ollama"
```bash
# Make sure Ollama is running:
ollama serve
```

### "Model not found"
```bash
# Download the model:
ollama pull llama3.2:3b
```

### Slow responses
- Use a smaller model (3B instead of 8B)
- Enable GPU acceleration (if you have NVIDIA GPU)
- Close other applications

### Out of memory
- Use smaller model: `llama3.2:3b`
- Close other applications
- Upgrade RAM

### Model download stuck
```bash
# Cancel (Ctrl+C) and retry:
ollama pull llama3.2:3b
```

## GPU Acceleration (Optional but Recommended)

If you have an NVIDIA GPU, Ollama will automatically use it for **10-50x faster** inference!

### Check GPU Usage:
```bash
# Linux/Mac:
nvidia-smi

# Windows:
nvidia-smi.exe
```

You should see `ollama` using GPU memory when queries are running.

## Comparing Local vs Cloud

| Feature | Local (Ollama) | Cloud (Claude/GPT-4) |
|---------|----------------|----------------------|
| **Cost** | Free | $0.01-0.03 per query |
| **Privacy** | 100% Private | Data sent to API |
| **Speed** | 5-15 seconds | 2-5 seconds |
| **Quality** | Very Good | Excellent |
| **Rate Limits** | None | API dependent |
| **Internet** | Not needed* | Required |
| **Setup** | 5 minutes | Instant |

*Internet needed only for initial model download

## Example Workflow

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Run the app
python legal_rag_app.py

# Browser: http://localhost:7860
# 1. Select "ollama"
# 2. Model: llama3.1:8b (or leave empty for default)
# 3. Click "Initialize System"
# 4. Ask: "What constitutes wrongful termination?"
# 5. Get answer with reasoning and citations!
```

## Advanced: Running Different Models

### Try Multiple Models:
```bash
# Download several models
ollama pull llama3.2:3b
ollama pull mistral:7b
ollama pull qwen2.5:7b

# In web interface, switch between them:
# Just enter model name and re-initialize
```

### Custom Models:
You can even create custom fine-tuned models with Ollama's Modelfile system.

## Benefits of Local Deployment

1. **Privacy**: Your legal queries never leave your machine
2. **Cost**: Zero API costs, unlimited queries
3. **Control**: Full control over model, parameters, data
4. **Compliance**: Meets strict data privacy requirements
5. **Reliability**: No dependency on external services
6. **Customization**: Can fine-tune models on your data

## Next Steps

After setup:
1. Test with simple queries
2. Experiment with different models
3. Adjust temperature in `legal_rag.py` (line ~190)
4. Fine-tune chunk size in `rag_pipeline.py`
5. Add more legal documents to expand coverage

## Support

- **Ollama Docs**: https://ollama.ai/docs
- **Model Library**: https://ollama.ai/library
- **Community**: https://github.com/ollama/ollama/discussions

---

**Enjoy your free, private Legal RAG system! ⚖️**
