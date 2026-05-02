# Enterprise RAG Architecture: Autonomous Technical Mentor

## 📌 Executive Summary
This project is a production-grade Retrieval-Augmented Generation (RAG) application deployed on Microsoft Azure. It functions as an interactive L3 AI Technical Mentor, designed to ingest complex technical documentation and provide precise, hallucination-free debugging guidance. 

The system architecture features a decoupled vector search pipeline, conversational memory management, and a containerized deployment strategy optimized for cloud compute constraints.

## 🏗️ System Architecture & Tech Stack
* **Frontend UI:** [Chainlit](https://chainlit.io/) (Provides a stateful, ChatGPT-like interface)
* **Orchestration:** [LangChain](https://python.langchain.com/) (Manages the conversational retrieval chain)
* **LLM Engine:** [Groq](https://groq.com/) using `llama-3.1-8b-instant` (Ultra-fast inference)
* **Vector Database:** [Pinecone](https://www.pinecone.io/) (Serverless vector storage and cosine similarity search)
* **Embeddings:** HuggingFace `all-MiniLM-L6-v2` (Local embedding generation)
* **Infrastructure:** Docker & Azure App Service (F1 Tier)

## 🚀 Key Engineering Features
1. **Conversational Memory (Stateful RAG):** Implements `ChatMessageHistory` and a History-Aware Retriever to contextualize follow-up questions, allowing for seamless, human-like technical troubleshooting.
2. **Context Override Prevention:** Utilizes advanced prompt engineering to strictly separate database-retrieved facts from ongoing chat history, ensuring the AI prioritizes explicit instructions over generic database matches.
3. **Optimized Cloud Deployment:** Containerized via Docker (`linux/amd64` platform target) and deployed to Azure. The pipeline is optimized to eliminate dependency bloat (resolving Uvicorn/Chainlit conflicts) to minimize container footprint and prevent Azure "Cold Start" timeouts.
4. **Automated Vector Ingestion:** Includes a custom data pipeline (`ingest.py`) with optimized semantic chunking (`RecursiveCharacterTextSplitter` at 1500 tokens) to ensure complete markdown files remain intact during vectorization.

## 💻 Local Development Setup

### 1. Environment Configuration
Create a `.env` file in the root directory with the following keys:
```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key 


### 2. Installation

python -m venv venv
source venv/bin/activate
pip install -r requirements.txt


### 3. Running the Application 

chainlit run ui.py -w


### 4. Docker Deployment

docker build --platform linux/amd64 -t enterprise-rag-app:v1 .
docker run -p 8000:8000 --env-file .env enterprise-rag-app:v1