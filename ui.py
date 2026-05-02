import os
import chainlit as cl
from dotenv import load_dotenv
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_groq import ChatGroq
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains import create_history_aware_retriever
from langchain_community.chat_message_histories import ChatMessageHistory

load_dotenv()

# 1. Initialize AI components once when the user opens the chat
@cl.on_chat_start
async def on_chat_start():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = PineconeVectorStore(index_name="enterprise-rag-index", embedding=embeddings)
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
    
    llm = ChatGroq(model_name="llama-3.1-8b-instant", temperature=0)
    
    # History-Aware Retriever
    contextualize_q_prompt = ChatPromptTemplate.from_messages([
        ("system", "Given a chat history and the latest user question, formulate a standalone question. Do NOT answer it, just reformulate it."),
        MessagesPlaceholder("chat_history"),
        ("human", "{input}"),
    ])
    history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_q_prompt)
    
    # QA Prompt - Upgraded to prevent Context Override
    mentor_system_prompt = """
    You are an elite L3 AI Engineering Career Coach and Technical Mentor. 
    Your tone is empathetic, highly technical, and strictly focused on system design and debugging.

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
    
    qa_chain = create_stuff_documents_chain(llm, qa_prompt)
    rag_chain = create_retrieval_chain(history_aware_retriever, qa_chain)
    
    # Store the chain and a fresh memory buffer in the UI session
    cl.user_session.set("rag_chain", rag_chain)
    cl.user_session.set("chat_history", ChatMessageHistory())
    
    await cl.Message(content="Hello! I am your AI Technical Mentor. How can I help you build and deploy AI models today?").send()
    
# 2. Handle incoming messages from the UI
@cl.on_message
async def on_message(message: cl.Message):
    rag_chain = cl.user_session.get("rag_chain")
    chat_history = cl.user_session.get("chat_history")
    
    # Call the RAG chain
    res = await rag_chain.ainvoke(
        {"input": message.content, "chat_history": chat_history.messages}
    )
    
    # Update memory
    chat_history.add_user_message(message.content)
    chat_history.add_ai_message(res["answer"])
    
    # Send ONLY the standard answer to the UI
    await cl.Message(content=res["answer"]).send()