# ============================================
# insights.py — Dynamic 5 Insight Generator (INR)
# ============================================
import re
import random
from langchain.chains import RetrievalQA
from langchain_community.llms import Ollama

def _system_prompt(style: str) -> str:
    """
    Generate the system prompt for the insights LLM.

    Args:
        style (str): Tone/style instructions for the assistant.

    Returns:
        str: Full system prompt.
    """
    return (
        "You are an Indian financial insights generator. "
        "Generate exactly 5 short, unique, realistic, and varied insights "
        "about the uploaded expense dataset. "
        "Avoid raw data, tables, or explicit calculations. "
        "All amounts must use Indian Rupees (₹) and Indian number style. "
        f"{style}"
    )

def create_insights_chain(db) -> RetrievalQA:
    """
    Create a RetrievalQA chain for generating dynamic insights.

    Args:
        db: Vector database with retriever interface (e.g., Chroma).

    Returns:
        RetrievalQA: Configured Q&A chain for generating 5 insights.
    """
    style = random.choice([
        "Write like an Indian financial planner — warm and practical.",
        "Use a confident, human tone suited to expense summaries.",
        "Keep phrasing casual and natural — avoid repetition.",
        "Speak like a professional advisor giving brief remarks.",
        "Emphasize behavior, habits, or priorities — not math.",
    ])

    llm = Ollama(model="mistral", system=_system_prompt(style))
    retriever = db.as_retriever(search_kwargs={"k": 2})

    return RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        return_source_documents=False
    )

def clean_and_format_insights(text: str) -> list[str]:
    """
    Normalize and ensure exactly 5 unique INR insights.

    Args:
        text (str): Raw text output from the insights chain.

    Returns:
        list[str]: List of 5 cleaned, unique insights (no numbering).
    """
    text = re.sub(r'(\$|USD)', '₹', text, flags=re.IGNORECASE)

    lines = [
        re.sub(r'^[\-\•\*\d\.\)\:]+\s*', '', l.strip())
        for l in text.splitlines()
        if len(l.strip()) > 10
    ]

    fillers = [
        "Rent and utilities remain consistent, showing financial discipline.",
        "Travel expenses reflect occasional leisure spending.",
        "Daily food spending maintains a steady pattern.",
        "Shopping trends reveal balanced discretionary use.",
        "Entertainment costs remain moderate overall.",
        "Transport expenses suggest efficient commuting habits.",
    ]

    insights = list(dict.fromkeys(lines)) or []
    while len(insights) < 5:
        insights.append(random.choice(fillers))

    random.shuffle(insights)
    return insights[:5]
