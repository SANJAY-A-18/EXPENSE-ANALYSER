# ============================================
# app.py — FastAPI Expense Analyzer (INR)
# ============================================
import os
import re
import uuid
import shutil
import tempfile
import threading
from db import build_vector_db
from qa import create_qa_chain
from loader import load_and_split
import insights as insights_module
from fastapi.responses import JSONResponse
from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="🇮🇳 Expense Analyzer", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOADS = {} 

def _replace_usd_with_inr(text: str) -> str:
    """Replace USD symbols with ₹ in a string."""
    return re.sub(r'(\$|USD)', '₹', text, flags=re.IGNORECASE)

def _generate_insights_background(upload_id: str):
    """Run dynamic 5-insight generation in a background thread."""
    entry = UPLOADS.get(upload_id)
    if not entry:
        return
    try:
        chain = insights_module.create_insights_chain(entry['db'])
        query = (
            "Based on the uploaded CSV data, generate 5 short, unique, "
            "and realistic financial insights in Indian Rupees (₹). "
            "Avoid raw numbers or calculations."
        )
        result = chain.invoke({"query": query})
        raw = result.get("result", "") if isinstance(result, dict) else str(result)
        formatted = insights_module.clean_and_format_insights(raw)
        entry['insights'] = formatted
    except Exception as e:
        entry['insights'] = f"Error generating insights: {e}"

@app.post("/upload")
async def upload_csv(file: UploadFile):
    """
    Upload CSV, create fresh vector DB, and start background insight generation.

    Returns:
        dict: upload_id and row_count
    """
    if not file.filename.endswith(".csv"):
        return JSONResponse({"error": "Only CSV files are allowed."}, status_code=400)

    temp_dir = tempfile.gettempdir()
    os.makedirs(temp_dir, exist_ok=True)
    local_path = os.path.join(temp_dir, f"{uuid.uuid4().hex}_{file.filename}")
    with open(local_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        chunks, row_count = load_and_split(local_path)
    except Exception as e:
        return JSONResponse({"error": f"Error processing CSV: {e}"}, status_code=400)

    try:
        db, persist_dir = build_vector_db(chunks, create_fresh=True)
    except Exception as e:
        return JSONResponse({"error": f"Error building vector DB: {e}"}, status_code=500)

    qa_chain = create_qa_chain(db)

    upload_id = uuid.uuid4().hex
    UPLOADS[upload_id] = {
        "db": db,
        "persist_dir": persist_dir,
        "qa_chain": qa_chain,
        "insights": None,
        "row_count": row_count
    }

    if row_count >= 10:
        threading.Thread(
            target=_generate_insights_background, args=(upload_id,), daemon=True
        ).start()

    return {"upload_id": upload_id, "row_count": row_count}

@app.get("/insights/{upload_id}")
def get_insights(upload_id: str):
    """
    Retrieve 5 dynamic INR insights (once ready).

    Returns:
        dict: status and insights list
    """
    entry = UPLOADS.get(upload_id)
    if not entry:
        return JSONResponse({"error": "Upload ID not found."}, status_code=404)

    insights = entry.get("insights")
    if not insights:
        return {"status": "pending", "insights": None}
    return {"status": "ready", "insights": insights}

@app.post("/query/{upload_id}")
async def query_qa(upload_id: str, query: str = Form(...)):
    """
    Query the uploaded CSV data via QA chain.

    Returns:
        dict: answer and sources
    """
    entry = UPLOADS.get(upload_id)
    if not entry:
        return JSONResponse({"error": "Upload ID not found."}, status_code=404)

    try:
        result = entry['qa_chain'].invoke({"query": query})
        answer = result.get("result") if isinstance(result, dict) else str(result)
        answer = _replace_usd_with_inr(answer)

        sources = []
        if isinstance(result, dict):
            sources = list({
                doc.metadata.get("source")
                for doc in result.get("source_documents", [])
                if doc.metadata.get("source")
            })

        return {"answer": answer, "sources": sources or []}
    except Exception as e:
        return {"error": str(e)}

@app.on_event("shutdown")
def cleanup():
    """Clean up all temporary vector DB directories on shutdown."""
    for entry in UPLOADS.values():
        persist_dir = entry.get("persist_dir")
        if persist_dir and os.path.exists(persist_dir):
            try:
                shutil.rmtree(persist_dir)
            except Exception:
                pass
            