# 💰 Expense Analyzer (INR-Based)

An intelligent expense analysis tool powered by **FastAPI**, **LangChain**, and **Ollama (Mistral)**. It lets users upload CSV files, analyze expenses, generate insights, and ask natural questions — all with Indian Rupee (₹) context.

---

## 🏷️ Overview

Expense Analyzer automatically:
- Reads your expense data from a CSV file
- Formats all currency values into **₹ with Indian number system**
- Builds a **vector database** using **ChromaDB** and **Ollama embeddings**
- Generates **5 short, natural, Indian-style insights**
- Lets you **chat with your data** using **Mistral LLM**

You can use it via:
- 🌐 A clean **web interface** (`cb.html`)
- 💻 A **console chatbot** (`chat.py`)

---

## 🚀 Features

- 📤 Upload CSV files directly.  
- 💬 Ask questions like:  
  - “Which category had the highest expenses?”  
  - “What were my average monthly grocery costs?”  
- 📊 Auto-generated 5 financial insights in ₹.  
- 💱 All outputs are localized to Indian Rupees (₹).  
- 🌗 Light/Dark theme support for the web UI.  
- ⚡ Fast, asynchronous insight generation.

---

## 🧩 Project Structure

📦 expense-analyzer/
├── app.py # FastAPI backend for uploads, queries, and insights
├── chat.py # Console chatbot for expense Q&A
├── db.py # Chroma vector database builder
├── loader.py # Loads and preprocesses CSV files (₹ formatting)
├── qa.py # Mistral-based question-answering chain
├── insights.py # Dynamic 5-insight generator
├── cb.html # Web-based frontend
└── README.md # Project documentation

---

## ⚙️ Tech Stack

| Component       | Technology                            |
|-----------------|------------------------------------|
| Backend         | FastAPI                            |
| LLM Framework   | LangChain                         |
| Models          | Ollama (Mistral, nomic-embed-text)|
| Database        | Chroma                            |
| Frontend        | HTML, CSS, JavaScript             |
| Data Handling   | Pandas                            |

---

## 🧠 How It Works

1. Upload your expense CSV file
2. Data is cleaned and formatted in **Indian Rupees (₹)**
3. The app builds a **vector database** using **embeddings**
4. A background thread generates **5 unique financial insights**
5. You can then **chat** with your uploaded data

---

## 🖥️ Installation & Usage

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-username/expense-analyzer.git
cd expense-analyzer
```

### 2️⃣ Start Ollama and Pull Required Models
Make sure you have [Ollama](https://ollama.ai) installed.
```bash
ollama pull mistral
ollama pull nomic-embed-text
```

### 3️⃣ Install Dependencies
```bash
pip install fastapi uvicorn langchain langchain-community langchain-ollama chromadb pandas
```

### 4️⃣ Run the Backend
```bash
uvicorn app:app --reload
```

Backend runs on [**http://127.0.0.1:8000**](http://127.0.0.1:8000)

### 5️⃣ Open the Frontend

Open `cb.html` in any browser — it connects automatically to the backend.

You can now:  
- Upload your CSV file 📄  
- Wait a few seconds for insights ⚡  
- Ask questions 💬  

---

## 🧑‍💻 CLI Mode (Alternative)

You can also use the **console chatbot** directly:

python chat.py

You’ll be prompted to upload your CSV and can ask questions interactively.

---

## 🧹 Cleanup

All temporary vector databases are automatically deleted on shutdown.  
No sensitive data is stored after use.

---

## 🧑‍🏫 Author

**Sanjay A**  
📍 Built with ❤️ using FastAPI + LangChain + Ollama  

---

## 🪪 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## ⭐ Support

If you like this project, consider giving it a **⭐ on GitHub** — it helps a lot!
