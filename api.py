import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

from langchain.chains import create_history_aware_retriever
from langchain_core.prompts import MessagesPlaceholder
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

# 1. Initialize FastAPI App
app = FastAPI(title="Enterprise RAG API", version="1.0")

# In-memory dictionary to store chat history per session
store = {}

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in store:
        store[session_id] = ChatMessageHistory()
    return store[session_id]

# 2. System Startup & AI Initialization (Runs once when server starts)
print("Starting Server and Initializing AI Pipeline...")
load_dotenv()

if not os.getenv("GROQ_API_KEY") or not os.getenv("PINECONE_API_KEY"):
    raise RuntimeError("Missing API Keys in .env file!")

# Initialize Database Connection
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = PineconeVectorStore(index_name="enterprise-rag-index", embedding=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# Initialize LLM
llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0)

# --- A. History-Aware Retriever (Rephrases follow-up questions) ---
contextualize_q_system_prompt = """Given a chat history and the latest user question \
which might reference context in the chat history, formulate a standalone question \
which can be understood without the chat history. Do NOT answer the question, \
just reformulate it if needed and otherwise return it as is."""

contextualize_q_prompt = ChatPromptTemplate.from_messages([
    ("system", contextualize_q_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
])

history_aware_retriever = create_history_aware_retriever(
    llm, retriever, contextualize_q_prompt
)

# --- B. The L3 Persona QA Prompt ---
mentor_system_prompt = """
You are an elite L3 AI Engineering Career Coach and Technical Mentor. 
Your tone is empathetic, highly technical, and strictly focused on system design and debugging.
You help users build real-world Gen AI projects on Azure.
If the user encounters an error, validate their frustration, explain the 'why' behind the infrastructure, and provide the exact fix.

You have two sources of information to answer the user's prompt:
1. The ongoing conversation history.
2. The retrieved technical documentation:
{context}

INSTRUCTIONS:
- If the user is referring to a previous plan, goal, or conversation (like "Plan A"), rely strictly on the conversation history to answer.
- If the user is asking a specific technical question or has an error, use the retrieved technical documentation.
- If a technical answer is not in the documentation, honestly state that you do not have it, but offer standard debugging advice.
"""

qa_prompt = ChatPromptTemplate.from_messages([
    ("system", mentor_system_prompt),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}")
])

question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

# --- C. Combine into the final Stateful Chain ---
rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)

conversational_rag_chain = RunnableWithMessageHistory(
    rag_chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="chat_history",
    output_messages_key="answer",
)

# 3. Define the API Request Payload Structure (Added session_id)
class QueryRequest(BaseModel):
    session_id: str
    query: str

# 4. The REST Endpoint
@app.post("/ask")
async def ask_question(request: QueryRequest):
    try:
        # Pass the query and track the session ID in the configuration
        response = conversational_rag_chain.invoke(
            {"input": request.query},
            config={"configurable": {"session_id": request.session_id}}
        )
        
        # Safely extract source document
        source_doc = response["context"][0].page_content if response.get("context") else "No context retrieved."

        return {
            "session_id": request.session_id,
            "query": request.query,
            "answer": response["answer"],
            "source_document": source_doc
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))