#!/usr/bin/env python3
"""
Legal RAG System - Gradio Web Interface
Interactive interface for legal queries with reasoning and citations
"""

import gradio as gr
import os
from vector_db import LegalVectorDB
from legal_rag import LegalRAG, LegalResponse
from typing import Tuple, List


# Global variables
vector_db = None
rag_system = None


def initialize_system(api_key: str, provider: str = "ollama", model: str = "") -> str:
    """Initialize the RAG system"""
    global vector_db, rag_system
    
    try:
        # Initialize vector database
        if vector_db is None:
            vector_db = LegalVectorDB(db_path="./chroma_db", collection_name="legal_docs")
        
        # Check if database has data
        if vector_db.collection.count() == 0:
            return "❌ Error: Vector database is empty. Please run rag_pipeline.py and vector_db.py first to index documents."
        
        # Initialize RAG system
        if provider == "ollama":
            # No API key needed for local Ollama
            rag_system = LegalRAG(
                vector_db=vector_db,
                provider=provider,
                model=model if model else "llama3.2:3b"
            )
        else:
            # API key required for cloud providers
            if not api_key:
                return f"❌ Error: API key required for {provider}"
            rag_system = LegalRAG(
                vector_db=vector_db,
                api_key=api_key,
                provider=provider,
                model=model if model else None
            )
        
        stats = vector_db.get_collection_stats()
        
        if provider == "ollama":
            return f"""✅ System initialized successfully with LOCAL model!

📊 Database Statistics:
- Total indexed chunks: {stats['total_chunks']}
- Unique courts: {stats.get('unique_courts', 0)}
- Coverage: Indian Labor Law

🤖 LLM Provider: {provider.upper()} (LOCAL - No API costs!)
Model: {rag_system.model}

✨ 100% Privacy - Everything runs on your machine
Ready to answer your legal queries!"""
        else:
            return f"""✅ System initialized successfully!

📊 Database Statistics:
- Total indexed chunks: {stats['total_chunks']}
- Unique courts: {stats.get('unique_courts', 0)}
- Coverage: Indian Labor Law

🤖 LLM Provider: {provider.upper()}
Model: {rag_system.model}
Ready to answer your legal queries!"""
        
    except Exception as e:
        return f"❌ Error initializing system: {str(e)}"


def process_query(
    query: str,
    n_results: int,
    court_filter: str,
    api_key: str,
    provider: str,
    model: str
) -> Tuple[str, str, str, str]:
    """Process a legal query and return formatted results"""
    global rag_system
    
    if not query.strip():
        return "Please enter a legal question.", "", "", ""
    
    # Initialize if needed
    if rag_system is None:
        init_msg = initialize_system(api_key, provider, model)
        if "Error" in init_msg:
            return init_msg, "", "", ""
    
    try:
        # Build filters
        filters = {}
        if court_filter and court_filter != "All Courts":
            filters['court'] = court_filter
        
        # Query the system
        response = rag_system.query(
            question=query,
            n_contexts=n_results,
            filters=filters if filters else None
        )
        
        # Format reasoning
        reasoning_text = "**REASONING PROCESS:**\n\n"
        for i, step in enumerate(response.reasoning_steps, 1):
            reasoning_text += f"{i}. {step}\n\n"
        
        # Format answer
        answer_text = f"**ANSWER:**\n\n{response.answer}\n\n"
        answer_text += f"**Confidence Level:** {response.confidence}"
        
        # Format citations
        citations_text = "**RELEVANT LEGAL CASES:**\n\n"
        for i, ctx in enumerate(response.retrieved_contexts, 1):
            citations_text += f"**[{i}] {ctx.title}**\n"
            citations_text += f"- **Court:** {ctx.court}\n"
            citations_text += f"- **Date:** {ctx.publish_date}\n"
            citations_text += f"- **Relevance:** {ctx.relevance_score:.1%}\n"
            citations_text += f"- **Section:** {ctx.section_type}\n"
            
            if ctx.citations:
                citations_text += f"- **Cited Cases:** {', '.join(ctx.citations[:2])}\n"
            
            citations_text += f"\n**Excerpt:**\n> {ctx.text[:300]}...\n\n"
            citations_text += "---\n\n"
        
        # Format limitations
        limitations_text = "**IMPORTANT LIMITATIONS:**\n\n"
        if response.limitations:
            for limitation in response.limitations:
                limitations_text += f"⚠️ {limitation}\n\n"
        else:
            limitations_text += "No specific limitations noted.\n\n"
        
        limitations_text += "\n**Disclaimer:** This is an AI-powered legal research tool. Always consult with a qualified legal professional for specific legal advice."
        
        return reasoning_text, answer_text, citations_text, limitations_text
        
    except Exception as e:
        error_msg = f"❌ Error processing query: {str(e)}"
        return error_msg, "", "", ""


# Sample queries for quick testing
SAMPLE_QUERIES = [
    "When can an employee claim wrongful termination under Indian law?",
    "What are the legal requirements for paying minimum wages?",
    "How is gratuity calculated for employees?",
    "What constitutes unfair labor practice in India?",
    "What are the rights of contract laborers?",
    "How should workplace sexual harassment complaints be handled?",
    "What is the process for trade union registration?",
    "What are the safety requirements under the Factories Act?"
]


def create_interface():
    """Create and launch the Gradio interface"""
    
    with gr.Blocks(title="Legal RAG - Indian Labor Law Assistant", theme=gr.themes.Soft()) as demo:
        
        gr.Markdown("""
        # ⚖️ Legal RAG System - Indian Labor Law Assistant
        
        Ask questions about Indian labor law and get AI-powered answers with legal citations and reasoning.
        
        **Covered Topics:** Industrial Disputes, Wages, Gratuity, Factories Act, Trade Unions, Contract Labor, POSH
        
        **🆓 Local Mode:** Use Ollama for 100% free, private operation (no API costs!)
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                # API Configuration
                with gr.Accordion("⚙️ Configuration", open=True):
                    provider_radio = gr.Radio(
                        choices=["ollama", "anthropic", "openai"],
                        value="ollama",
                        label="LLM Provider",
                        info="Ollama = Free & Local | Others = API required"
                    )
                    
                    model_input = gr.Textbox(
                        label="Model Name (Optional)",
                        placeholder="Leave empty for defaults: llama3.2:3b (ollama), claude-3-5-sonnet (anthropic), gpt-4 (openai)",
                        value=""
                    )
                    
                    api_key_input = gr.Textbox(
                        label="API Key (Only for Anthropic/OpenAI)",
                        type="password",
                        placeholder="Not needed for Ollama - Leave empty",
                        value=""
                    )
                    
                    with gr.Accordion("📖 Ollama Setup Instructions", open=False):
                        gr.Markdown("""
                        **Using Ollama (Recommended for Local/Free):**
                        
                        1. Install Ollama: https://ollama.ai/download
                        2. Start Ollama: `ollama serve`
                        3. Model will auto-download on first use
                        
                        **Recommended Models:**
                        - `llama3.2:3b` - Fast, 2GB (default)
                        - `llama3.1:8b` - Better quality, 4.7GB
                        - `mistral:7b` - Good balance, 4.1GB
                        - `qwen2.5:7b` - Excellent reasoning, 4.7GB
                        
                        **Check available models:** `ollama list`
                        """)
                    
                    init_btn = gr.Button("🚀 Initialize System", variant="primary")
                    init_output = gr.Textbox(label="System Status", lines=10)
                
                # Query Input
                gr.Markdown("### 💬 Ask a Legal Question")
                
                query_input = gr.Textbox(
                    label="Your Question",
                    placeholder="e.g., When can an employee claim wrongful termination?",
                    lines=3
                )
                
                with gr.Row():
                    n_results_slider = gr.Slider(
                        minimum=3,
                        maximum=10,
                        value=5,
                        step=1,
                        label="Number of cases to retrieve"
                    )
                    court_filter = gr.Dropdown(
                        choices=["All Courts", "Supreme Court", "High Court", "Industrial Tribunal"],
                        value="All Courts",
                        label="Filter by Court"
                    )
                
                submit_btn = gr.Button("🔍 Search & Analyze", variant="primary", size="lg")
                
                # Sample queries
                gr.Markdown("### 📋 Sample Questions")
                sample_buttons = []
                for query in SAMPLE_QUERIES[:4]:
                    btn = gr.Button(query, size="sm")
                    sample_buttons.append(btn)
            
            with gr.Column(scale=3):
                # Results tabs
                with gr.Tabs():
                    with gr.Tab("💡 Answer"):
                        answer_output = gr.Markdown()
                    
                    with gr.Tab("📋 Reasoning"):
                        reasoning_output = gr.Markdown()
                    
                    with gr.Tab("📚 Citations"):
                        citations_output = gr.Markdown()
                    
                    with gr.Tab("⚠️ Limitations"):
                        limitations_output = gr.Markdown()
        
        # Event handlers
        init_btn.click(
            fn=initialize_system,
            inputs=[api_key_input, provider_radio, model_input],
            outputs=[init_output]
        )
        
        submit_btn.click(
            fn=process_query,
            inputs=[query_input, n_results_slider, court_filter, api_key_input, provider_radio, model_input],
            outputs=[reasoning_output, answer_output, citations_output, limitations_output]
        )
        
        # Sample query buttons
        for btn in sample_buttons:
            btn.click(
                fn=lambda q: q,
                inputs=[btn],
                outputs=[query_input]
            )
        
        # Footer
        gr.Markdown("""
        ---
        **About:** This system uses RAG (Retrieval-Augmented Generation) to provide legal insights based on 4,900+ Indian court judgments.
        
        **🆓 Local Mode (Ollama):** 100% free, runs on your computer, no API costs, complete privacy
        
        **☁️ Cloud Mode (Anthropic/OpenAI):** Higher quality but requires API key and incurs costs
        
        ⚠️ **Disclaimer:** This is for research and informational purposes only. Not a substitute for professional legal advice.
        """)
    
    return demo


if __name__ == "__main__":
    print("Starting Legal RAG Web Interface...")
    print("\n" + "="*80)
    print("SETUP INSTRUCTIONS:")
    print("="*80)
    print("\n1. Make sure you've run the following scripts first:")
    print("   - python rag_pipeline.py  (to process documents)")
    print("   - python vector_db.py     (to build vector index)")
    print("\n2. Choose your LLM provider:")
    print("\n   OPTION A - LOCAL (FREE, RECOMMENDED):")
    print("   - Install Ollama from: https://ollama.ai/download")
    print("   - Start Ollama: ollama serve")
    print("   - Select 'ollama' in the web interface")
    print("   - Model will auto-download on first use")
    print("\n   OPTION B - CLOUD (REQUIRES API KEY):")
    print("   - For Anthropic: export ANTHROPIC_API_KEY='your-key'")
    print("   - For OpenAI: export OPENAI_API_KEY='your-key'")
    print("\n3. The web interface will open automatically")
    print("="*80 + "\n")
    
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
