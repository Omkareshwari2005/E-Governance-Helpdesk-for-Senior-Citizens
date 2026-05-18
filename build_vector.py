from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
import os

all_docs = []

for file in os.listdir("data"):
    if file.endswith(".txt"):
        loader = TextLoader(f"data/{file}")
        docs = loader.load()
        all_docs.extend(docs)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

split_docs = text_splitter.split_documents(all_docs)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

vectorstore = FAISS.from_documents(
    split_docs,
    embeddings
)

vectorstore.save_local("vectorstore")

print("Vector database created successfully!")