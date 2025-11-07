# ============================================
# chat.py — Console Chatbot for Expense Analysis
# ============================================
import os
import re
import threading
import traceback
from qa import create_qa_chain
from loader import load_and_split
import insights as insights_module
from db import build_vector_db, cleanup_persist_dir

INSIGHTS_RESULT = {"ready": False, "text": None, "error": None}
INSIGHTS_LOCK = threading.Lock()

def _replace_usd_with_inr(text: str) -> str:
    """Replace any USD symbols with ₹."""
    return re.sub(r'(\$|USD)', '₹', text, flags=re.IGNORECASE)

def generate_insights_in_thread(db):
    """Run dynamic 5-insight generation asynchronously."""
    try:
        chain = insights_module.create_insights_chain(db)
        query = (
            "Generate 5 unique, short, natural Indian-style financial insights. "
            "Use ₹ and avoid raw data or tables."
        )
        result = chain.invoke({"query": query})
        raw = result.get("result", "") if isinstance(result, dict) else str(result)
        formatted = insights_module.clean_and_format_insights(raw)

        with INSIGHTS_LOCK:
            INSIGHTS_RESULT.update({"text": formatted, "ready": True})
    except Exception as e:
        with INSIGHTS_LOCK:
            INSIGHTS_RESULT.update({
                "error": f"{e}\n{traceback.format_exc()}",
                "ready": True
            })

def main():
    print("\nExpense Analyzer:")
    print("=================\n")

    file_path = input("📂  Enter CSV file path: ").strip()
    if not os.path.exists(file_path):
        print("❌  File not found.")
        return

    print("\n⏳  Loading data...")
    chunks, row_count = load_and_split(file_path)
    print(f"✅  Loaded {row_count} rows.")

    print("🧠  Building fresh vector memory...")
    db, persist_dir = build_vector_db(chunks, create_fresh=True)
    print(f"✅  Vector DB created")

    print("🤖  Initializing Mistral LLM...")
    qa_chain = create_qa_chain(db)
    print("✅  Setup complete!\n")

    if row_count >= 10:
        print("💡  Generating 5 Dynamic Insights in background...\n")
        thread = threading.Thread(target=generate_insights_in_thread, args=(db,), daemon=True)
        thread.start()
    else:
        print("⚠️  Fewer than 10 rows — skipping insights generation.")

    try:
        while True:
            with INSIGHTS_LOCK:
                if INSIGHTS_RESULT["ready"] and INSIGHTS_RESULT["text"]:
                    print("\n🔍  5 Dynamic INR Insights:")
                    for idx, insight in enumerate(INSIGHTS_RESULT["text"], 1):
                        print(f"{idx}. {insight}")
                    INSIGHTS_RESULT["text"] = None  

                elif INSIGHTS_RESULT.get("error"):
                    print("\n⚠️  Insights generation failed:")
                    print(INSIGHTS_RESULT["error"])
                    INSIGHTS_RESULT["error"] = None

            query = input("❓  Ask a question (or 'exit'): ").strip()
            if query.lower() == "exit":
                print("\n👋  Exiting. Goodbye!\n")
                break
            if not query:
                continue

            try:
                result = qa_chain.invoke({"query": query})
                answer = result.get("result", "⚠️ No answer.") if isinstance(result, dict) else str(result)
                print("\n💬  Answer:\n", _replace_usd_with_inr(answer))

                if isinstance(result, dict):
                    sources = list({
                        d.metadata.get("source")
                        for d in result.get("source_documents", [])
                        if d.metadata.get("source")
                    })
                    print(f"📘  Sources: {sources or 'None'}")

            except Exception as e:
                print(f"⚠️  Error: {e}")

    finally:
        cleanup_persist_dir(persist_dir)

if __name__ == "__main__":
    main()