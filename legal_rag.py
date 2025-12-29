#!/usr/bin/env python3
"""
Legal RAG System - Main Application with Reasoning and Citations
Integrates retrieval, LLM reasoning, and citation tracking
"""

import os
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

# LLM imports (optional based on what's installed)
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


@dataclass
class RetrievedContext:
    """Represents a retrieved document chunk with metadata"""
    text: str
    title: str
    court: str
    publish_date: str
    section_type: str
    citations: List[str]
    relevance_score: float
    chunk_id: str
    doc_id: str


@dataclass
class LegalResponse:
    """Represents the AI's response with reasoning and citations"""
    answer: str
    reasoning_steps: List[str]
    retrieved_contexts: List[RetrievedContext]
    confidence: str
    limitations: List[str]


class LegalRAG:
    """Main RAG system for legal queries"""
    
    def __init__(
        self,
        vector_db,
        api_key: Optional[str] = None,
        provider: str = "ollama",  # "anthropic", "openai", or "ollama"
        model: Optional[str] = None
    ):
        """Initialize the RAG system"""
        self.vector_db = vector_db
        self.provider = provider
        
        # Initialize LLM client based on provider
        if provider == "anthropic":
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("Anthropic not installed. Run: pip install anthropic")
            self.client = anthropic.Anthropic(
                api_key=api_key or os.environ.get("ANTHROPIC_API_KEY")
            )
            self.model = model or "claude-3-5-sonnet-20241022"
        
        elif provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI not installed. Run: pip install openai")
            openai.api_key = api_key or os.environ.get("OPENAI_API_KEY")
            self.client = openai
            self.model = model or "gpt-4-turbo-preview"
        
        elif provider == "ollama":
            if not OLLAMA_AVAILABLE:
                raise ImportError("Ollama not installed. Run: pip install ollama")
            self.client = ollama
            self.model = model or "llama3.2:3b"  # Default to smaller model
            
            # Check if Ollama is running and model is available
            try:
                model_list = ollama.list()
                available_models = [m.get('name', m.get('model', '')) for m in model_list.get('models', [])]
                if not any(self.model in m for m in available_models):
                    print(f"⚠️  Model '{self.model}' not found locally.")
                    print(f"   Pulling model (this may take a few minutes)...")
                    ollama.pull(self.model)
                    print(f"✓ Model '{self.model}' ready!")
            except Exception as e:
                print(f"⚠️  Could not connect to Ollama: {e}")
                print(f"   Make sure Ollama is installed and running:")
                print(f"   - Install: https://ollama.ai/download")
                print(f"   - Start: 'ollama serve' in a terminal")
        
        else:
            raise ValueError(f"Unknown provider: {provider}. Use 'anthropic', 'openai', or 'ollama'")
        
        print(f"Initialized Legal RAG with {provider} ({self.model})")
    
    def retrieve_context(
        self,
        query: str,
        n_results: int = 5,
        filters: Optional[Dict] = None
    ) -> List[RetrievedContext]:
        """Retrieve relevant legal context for a query"""
        print(f"\n🔍 Retrieving context for: '{query}'")
        
        # Search vector database
        results = self.vector_db.search(query, n_results=n_results, filters=filters)
        
        # Parse results into RetrievedContext objects
        contexts = []
        for i, (doc, metadata, distance) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        )):
            # Parse citations from string
            citations = metadata.get('citations', '').split(', ') if metadata.get('citations') else []
            citations = [c for c in citations if c]  # Remove empty strings
            
            context = RetrievedContext(
                text=doc,
                title=metadata.get('title', 'Unknown'),
                court=metadata.get('court', 'Unknown'),
                publish_date=metadata.get('publish_date', 'Unknown'),
                section_type=metadata.get('section_type', 'General'),
                citations=citations,
                relevance_score=1 - distance,  # Convert distance to similarity
                chunk_id=metadata.get('chunk_id', f'chunk_{i}'),
                doc_id=metadata.get('doc_id', 'unknown')
            )
            contexts.append(context)
        
        print(f"✓ Retrieved {len(contexts)} relevant contexts")
        return contexts
    
    def build_prompt(self, query: str, contexts: List[RetrievedContext]) -> str:
        """Build prompt for LLM with query and retrieved contexts"""
        
        # Build context section
        context_text = ""
        for i, ctx in enumerate(contexts, 1):
            context_text += f"\n{'='*80}\n"
            context_text += f"LEGAL DOCUMENT {i}\n"
            context_text += f"Title: {ctx.title}\n"
            context_text += f"Court: {ctx.court}\n"
            context_text += f"Date: {ctx.publish_date}\n"
            context_text += f"Section: {ctx.section_type}\n"
            context_text += f"Relevance: {ctx.relevance_score:.2%}\n"
            context_text += f"\nContent:\n{ctx.text}\n"
            
            if ctx.citations:
                context_text += f"\nCited Cases: {', '.join(ctx.citations[:3])}\n"
        
        prompt = f"""You are a legal AI assistant specializing in Indian labor law. You help users understand legal concepts by analyzing case law and providing well-reasoned answers with proper citations.

USER QUERY:
{query}

RETRIEVED LEGAL DOCUMENTS:
{context_text}

INSTRUCTIONS:
1. Analyze the retrieved legal documents carefully
2. Provide a clear, well-reasoned answer to the user's query
3. Show your reasoning process step-by-step
4. Cite specific cases and legal principles from the documents
5. Acknowledge any limitations or uncertainties in your answer
6. Use professional but accessible language

Please structure your response as follows:

REASONING STEPS:
[List 3-5 clear reasoning steps showing how you analyzed the documents]

ANSWER:
[Provide a comprehensive answer to the query]

LEGAL CITATIONS:
[List the specific cases and their relevance, format: "Case Title (Court, Date) - [Brief relevance]"]

LIMITATIONS:
[Mention any limitations, caveats, or areas where the answer may be incomplete]

CONFIDENCE LEVEL:
[State your confidence: High/Medium/Low and why]
"""
        return prompt
    
    def parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the LLM response into structured format"""
        parsed = {
            'reasoning_steps': [],
            'answer': '',
            'citations': [],
            'limitations': [],
            'confidence': 'Medium'
        }
        
        current_section = None
        buffer = []
        
        for line in response_text.split('\n'):
            line_upper = line.upper().strip()
            
            # Detect section headers
            if 'REASONING STEPS:' in line_upper:
                current_section = 'reasoning'
                continue
            elif 'ANSWER:' in line_upper:
                if current_section == 'reasoning' and buffer:
                    parsed['reasoning_steps'] = [s.strip('- ').strip() for s in buffer if s.strip()]
                    buffer = []
                current_section = 'answer'
                continue
            elif 'LEGAL CITATIONS:' in line_upper or 'CITATIONS:' in line_upper:
                if current_section == 'answer' and buffer:
                    parsed['answer'] = '\n'.join(buffer).strip()
                    buffer = []
                current_section = 'citations'
                continue
            elif 'LIMITATIONS:' in line_upper:
                if current_section == 'citations' and buffer:
                    parsed['citations'] = [s.strip('- ').strip() for s in buffer if s.strip()]
                    buffer = []
                current_section = 'limitations'
                continue
            elif 'CONFIDENCE' in line_upper:
                if current_section == 'limitations' and buffer:
                    parsed['limitations'] = [s.strip('- ').strip() for s in buffer if s.strip()]
                    buffer = []
                current_section = 'confidence'
                # Try to extract confidence level from this line
                if 'HIGH' in line_upper:
                    parsed['confidence'] = 'High'
                elif 'LOW' in line_upper:
                    parsed['confidence'] = 'Low'
                else:
                    parsed['confidence'] = 'Medium'
                continue
            
            # Add content to buffer
            if line.strip():
                buffer.append(line)
        
        # Handle remaining buffer
        if current_section == 'answer' and buffer:
            parsed['answer'] = '\n'.join(buffer).strip()
        elif current_section == 'citations' and buffer:
            parsed['citations'] = [s.strip('- ').strip() for s in buffer if s.strip()]
        elif current_section == 'limitations' and buffer:
            parsed['limitations'] = [s.strip('- ').strip() for s in buffer if s.strip()]
        
        return parsed
    
    def query(
        self,
        question: str,
        n_contexts: int = 5,
        filters: Optional[Dict] = None
    ) -> LegalResponse:
        """Main method to answer a legal query"""
        print(f"\n{'='*80}")
        print(f"LEGAL QUERY: {question}")
        print(f"{'='*80}")
        
        # Step 1: Retrieve relevant contexts
        contexts = self.retrieve_context(question, n_results=n_contexts, filters=filters)
        
        # Step 2: Build prompt
        prompt = self.build_prompt(question, contexts)
        
        # Step 3: Get LLM response
        print(f"\n🤖 Generating legal analysis...")
        
        if self.provider == "anthropic":
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            response_text = response.content[0].text
        
        elif self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a legal AI assistant specializing in Indian labor law."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000
            )
            response_text = response.choices[0].message.content
        
        elif self.provider == "ollama":
            response = self.client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal AI assistant specializing in Indian labor law. Provide detailed, well-reasoned answers with proper citations."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                options={
                    "temperature": 0.3,  # More focused responses
                    "num_predict": 2000   # Max tokens
                }
            )
            response_text = response['message']['content']
        
        # Step 4: Parse response
        parsed = self.parse_response(response_text)
        
        # Step 5: Build LegalResponse object
        legal_response = LegalResponse(
            answer=parsed['answer'],
            reasoning_steps=parsed['reasoning_steps'],
            retrieved_contexts=contexts,
            confidence=parsed['confidence'],
            limitations=parsed['limitations']
        )
        
        print(f"✓ Analysis complete!")
        return legal_response
    
    def format_response(self, response: LegalResponse) -> str:
        """Format the response for display"""
        output = []
        
        output.append("\n" + "="*80)
        output.append("LEGAL ANALYSIS")
        output.append("="*80)
        
        # Reasoning steps
        if response.reasoning_steps:
            output.append("\n📋 REASONING PROCESS:")
            for i, step in enumerate(response.reasoning_steps, 1):
                output.append(f"  {i}. {step}")
        
        # Answer
        output.append(f"\n💡 ANSWER:")
        output.append(response.answer)
        
        # Citations
        output.append(f"\n📚 RELEVANT LEGAL CASES:")
        for i, ctx in enumerate(response.retrieved_contexts, 1):
            output.append(f"\n  [{i}] {ctx.title}")
            output.append(f"      Court: {ctx.court}")
            output.append(f"      Date: {ctx.publish_date}")
            output.append(f"      Relevance: {ctx.relevance_score:.1%}")
            if ctx.citations:
                output.append(f"      Cited: {', '.join(ctx.citations[:2])}")
        
        # Limitations
        if response.limitations:
            output.append(f"\n⚠️  LIMITATIONS:")
            for limitation in response.limitations:
                output.append(f"  • {limitation}")
        
        # Confidence
        output.append(f"\n🎯 CONFIDENCE LEVEL: {response.confidence}")
        
        output.append("\n" + "="*80)
        
        return '\n'.join(output)


if __name__ == "__main__":
    # This will be used by the web interface
    print("Legal RAG System - Core Engine")
    print("Use legal_rag_app.py to run the web interface")
