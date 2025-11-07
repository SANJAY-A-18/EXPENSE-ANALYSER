# ============================================
# qa.py — Mistral-based Q&A Chain (INR Context)
# ============================================
from langchain.chains import RetrievalQA
from langchain_community.llms import Ollama

def create_qa_chain(db):
    """
    Create a RetrievalQA chain using the Mistral model via Ollama.

    Focus:
        - Indian financial context
        - Always display amounts in Indian Rupees (₹)
        - Use lakh/crore formatting
        - Be concise, analytical, and conversational

    Args:
        db: A vector database with a retriever interface (e.g., Chroma).

    Returns:
        RetrievalQA: A configured Q&A chain with source documents returned.
    """
    llm = Ollama(
        model="mistral",
        system=(
            "You are an intelligent Indian financial assistant. "
            "All values represent Indian Rupees (₹) with proper lakh/crore formatting. "
            "Never mention USD or $. "
            "Be concise, analytical, and conversational. "
            "Use natural Indian financial phrasing."
        ),
    )

    retriever = db.as_retriever(search_kwargs={"k": 3})

    return RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=True
    )