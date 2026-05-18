from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import OllamaLLM
import os

all_docs = []

# LOAD DOCUMENTS
for file in os.listdir("data"):

    if file.endswith(".txt"):

        loader = TextLoader(
            f"data/{file}"
        )

        docs = loader.load()

        all_docs.extend(docs)

# SPLIT DOCUMENTS
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

split_docs = text_splitter.split_documents(
    all_docs
)

# EMBEDDINGS
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# VECTOR STORE
vectorstore = FAISS.from_documents(
    split_docs,
    embeddings
)

# LLM
llm = OllamaLLM(
    model="llama3.2"
)

# MAIN FUNCTION
def get_response(query):

    relevant_docs = vectorstore.similarity_search(
        query,
        k=3
    )

    context = "\n".join(
        [
            doc.page_content
            for doc in relevant_docs
        ]
    )

    prompt = f"""
You are an AI E-Governance Helpdesk.

Answer in very simple language
for senior citizens.

Context:
{context}

Question:
{query}
"""

    response = llm.invoke(prompt)

    return response