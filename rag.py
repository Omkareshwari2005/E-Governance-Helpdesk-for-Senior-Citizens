from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings
from langchain_ollama import OllamaLLM

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

vectorstore = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

llm = OllamaLLM(model="llama3.2")


def get_response(query, language):
    docs = vectorstore.similarity_search(query, k=3)

    context = "\n".join(
        [doc.page_content for doc in docs]
    )

    prompt = f"""
You are an E-Governance Helpdesk for Senior Citizens.

Answer in very simple language.

Give answer in {language} language.

Context:
{context}

Question:
{query}
"""

    response = llm.invoke(prompt)

    return response