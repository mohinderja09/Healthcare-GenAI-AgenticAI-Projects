# Healthcare GenAI and Agentic AI Projects

## Overview

A collection of personal projects exploring Generative AI,
Retrieval-Augmented Generation (RAG), Agentic AI,
LangGraph orchestration, and AI Quality Engineering.

## Technologies

- Python
- Ollama and Llama 3.2
- EmbeddingGemma
- ChromaDB
- LangGraph
- Streamlit
- Pandas

## Projects

### 1. Healthcare RAG Application
A prototype for retrieving healthcare claims information
and generating context-aware answers using a local LLM.

### 2. Healthcare AI Agent
A Python-based agent prototype exploring tool calling
and healthcare document retrieval.

### 3. LangGraph 837 Claims Workflow
A synthetic healthcare claims processing simulation
covering validation, EDI preparation, acknowledgments,
adjudication, and payment.

### 4. AI Quality Engineering Dashboard
A Streamlit prototype combining RAG question answering,
claims workflow simulation, test case generation,
and retrieval evaluation.

### 5. AI QA Job Search Assistant
An experimental application for identifying and
analyzing AI QA opportunities in India.

## Installation

Install Python and Ollama.

Download the local models:

    ollama pull llama3.2
    ollama pull embeddinggemma

Install Python dependencies:

    python -m pip install -r requirements.txt

## Running the Applications

Healthcare RAG:

    python rag_app.py

LangGraph claims workflow:

    python langgraph_837.py

AI Quality Engineering Dashboard:

    python -m streamlit run app.py

AI QA Job Search Assistant:

    python -m streamlit run ai_qa_job_agent.py

## Disclaimer

These are personal learning and development prototypes.

Healthcare data is synthetic, and claims workflows are
simulated. They are not production healthcare systems
or certified HIPAA-compliant EDI implementations.

Some modules may require additional configuration,
testing, or API credentials.
