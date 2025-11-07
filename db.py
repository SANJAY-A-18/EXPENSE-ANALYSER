# ============================================
# db.py — Build a fresh Chroma vector database
# ============================================
import os
import shutil
import tempfile
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

def build_vector_db(chunks, persist_directory=None, create_fresh=True):
    """
    Build a Chroma vector database from document chunks.

    Args:
        chunks (list): List of document chunks to embed.
        persist_directory (str, optional): Path to persist the database.
        create_fresh (bool): Whether to create a fresh temporary directory if persist_directory is None.

    Returns:
        tuple: (Chroma database object, path to persistence directory)
    """
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    if persist_directory is None and create_fresh:
        persist_directory = tempfile.mkdtemp(prefix="vecdb_")

    db = Chroma.from_documents(
        chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )

    return db, persist_directory

def cleanup_persist_dir(path):
    """
    Delete the temporary persist directory for cleanup.

    Args:
        path (str): Path to the directory to remove.
    """
    if path and os.path.exists(path):
        try:
            shutil.rmtree(path)
        except Exception:
            pass

