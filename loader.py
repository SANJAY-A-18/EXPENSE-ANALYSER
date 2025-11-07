# ============================================
# loader.py — Load CSV and prepare INR chunks
# ============================================
import re
import pandas as pd
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

def _is_number_like(x) -> bool:
    """
    Check if a value looks numeric (ignoring ₹, commas, and spaces).

    Args:
        x: Value to check.

    Returns:
        bool: True if numeric-like, False otherwise.
    """
    if x is None:
        return False
    s = re.sub(r'[₹,\s]', '', str(x))
    return bool(re.match(r'^-?\d+(\.\d+)?$', s))

def _to_number(x):
    """
    Convert a formatted numeric string to float safely.

    Args:
        x: Value to convert.

    Returns:
        float or None: Numeric value or None if conversion fails.
    """
    s = re.sub(r'[₹,\s]', '', str(x))
    try:
        return float(s)
    except Exception:
        return None

def format_inr(amount) -> str:
    """
    Format a number with Indian-style grouping and ₹ symbol.
    Example: 125000 → ₹1,25,000

    Args:
        amount: Numeric value to format.

    Returns:
        str: Formatted string in INR style.
    """
    try:
        n = int(round(float(amount)))
    except Exception:
        return str(amount)

    s = str(abs(n))
    if len(s) <= 3:
        grouped = s
    else:
        last3 = s[-3:]
        rem = s[:-3]
        parts = []
        while rem:
            parts.append(rem[-2:])
            rem = rem[:-2]
        parts.reverse()
        grouped = ",".join(parts) + "," + last3

    return f"{'−' if n < 0 else ''}₹{grouped}"

def load_and_split(file_path: str):
    """
    Load a CSV file, detect amount-like columns, format them as ₹ values,
    and create text chunks for embedding.

    Args:
        file_path (str): Path to the CSV file.

    Returns:
        tuple: (List of Document chunks, number of rows in CSV)
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise ValueError(f"❌ Error reading CSV: {e}")

    for col in df.columns:
        if any(k in col.lower() for k in ["amount", "price", "cost", "total"]):
            df[col] = df[col].apply(
                lambda x: format_inr(_to_number(x)) if _is_number_like(x) else x
            )

    text = "\n".join(
        [" | ".join([f"{c}: {row[c]}" for c in df.columns]) for _, row in df.iterrows()]
    )

    doc = Document(page_content=text, metadata={"source": file_path})
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents([doc])

    return chunks, len(df)