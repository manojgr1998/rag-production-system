# Enterprise RAG Project Setup Guide
To initialize a pure Gen AI orchestration project, a clean Python environment is required.

## Environment Setup
1. Open VS Code and navigate to your project directory.
2. Create a virtual environment to isolate your dependencies: `python -m venv venv`
3. Activate the environment:
   - Windows: `.\venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. Ensure your `requirements.txt` includes essential Gen AI libraries: `langchain`, `langchain-groq`, `pinecone-client`, and `sentence-transformers`.
5. Install dependencies: `pip install -r requirements.txt`