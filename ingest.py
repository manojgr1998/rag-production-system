import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.document_loaders import *
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore

# 1. Load Environment Variables (Security)
print("Loading environment variables...")
load_dotenv()
pinecone_api_key = os.getenv("PINECONE_API_KEY")

if not pinecone_api_key:
    raise ValueError("Error: PINECONE_API_KEY not found in .env file.")

# 2. Load the Document
# pdf_path = "data.pdf"
# print(f"Loading document: {pdf_path}...")
# loader = PyPDFLoader(pdf_path)
# documents = loader.load()

# This is the part that actually "accesses" and uses the loaders
loader = DirectoryLoader('./knowledge_base', glob="**/*.md", loader_cls=TextLoader)
documents = loader.load()

# 3. Chunking (Splitting text)
print("Chunking the document into smaller pieces...")
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=150
)
chunks = text_splitter.split_documents(documents)
#print(f"Successfully split the document into {len(chunks)} chunks.")
print(f"Successfully split {len(documents)} documents into {len(chunks)} chunks.")

# 4. Open-Source Embeddings (HuggingFace)
print("Initializing HuggingFace Embeddings...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 5. Connect and Push to Pinecone Cloud
index_name = "enterprise-rag-index"
print(f"Pushing {len(chunks)} vectors to Pinecone Index: '{index_name}'...")

# LangChain handles the batching automatically so we don't hit rate limits!
vectorstore = PineconeVectorStore.from_documents(
    documents=chunks,
    embedding=embeddings,
    index_name=index_name
)

print("\n--- SUCCESS ---")
print("All data successfully uploaded to Pinecone cloud!")