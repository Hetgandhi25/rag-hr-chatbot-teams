# RAG-Based HR Policy Chatbot — Microsoft Teams

A production-ready **Retrieval-Augmented Generation (RAG)** chatbot integrated with **Microsoft Teams**, built for **Ishan Technologies**. Employees can query HR policies directly within Teams and receive accurate, context-grounded responses — powered by a locally deployed **Mistral Large Language Model via Ollama**, eliminating external API dependency and ensuring zero inference cost. Deployed on a **DGX-based GPU infrastructure (NVIDIA GB10 with CUDA support)**, the system delivers efficient, scalable, and low-latency performance, while combining semantic retrieval with generative AI to provide highly relevant answers, minimize hallucinations, and maintain enterprise-grade data privacy and reliability.

---

## What It Does

- Ingests HR policy documents (PDF, DOCX, CSV, XLSX, TXT, JSON) from a local `data/` folder
- Splits and embeds all documents into a FAISS vector index using `all-MiniLM-L6-v2`
- On every employee query, retrieves the most relevant document chunks via semantic search
- Passes those chunks as context to **Mistral 7B** (running locally via Ollama) to generate an answer
- Maintains per-user conversation history in SQLite with automatic 30-minute session timeout
- Exposes everything as a Microsoft Teams bot via Azure Bot Framework + ngrok tunnel

---

## Project Structure

```
RAG_Code/
├── src/
│   ├── data_loader.py       # Multi-format document ingestion (PDF, DOCX, CSV, XLSX, TXT, JSON)
│   ├── embedding.py         # Document chunking + SentenceTransformer embedding generation
│   ├── vectorstore.py       # FAISS index build, save, load, and query
│   ├── search.py            # RAG orchestrator: retrieval + Ollama LLM generation
│   └── memory.py            # SQLite-backed per-session chat history
├── data/                    # Place your HR policy documents here
├── faiss_store/             # Auto-created: persisted FAISS index + metadata
├── app.py                   # CLI interface for local testing (no Teams needed)
├── bot.py                   # Microsoft Bot Framework activity handler
├── teams_server.py          # aiohttp HTTP server — exposes /api/messages endpoint
├── tunnel.py                # ngrok tunnel launcher (generates public HTTPS URL)
├── config.py                # Azure Bot Service credentials
├── check_db.py              # Utility to inspect SQLite chat history
├── chat_history.db          # Auto-created: SQLite conversation database
├── manifest.json            # Microsoft Teams app manifest for sideloading
└── requirements.txt         # Python dependencies
```

---

## Prerequisites

Before running anything, make sure you have the following installed and ready:

| Requirement | Notes |
|---|---|
| Python 3.10+ | [python.org](https://www.python.org/downloads/) |
| [Ollama](https://ollama.com/download) | Local LLM runtime — runs Mistral on your machine |
| [ngrok](https://ngrok.com/download) | Creates a public HTTPS URL for your local server |
| Azure Bot Service | Registered bot with App ID + Password (see Step 6 below) |
| Microsoft Teams | Admin access to sideload a custom app |
| Git | To clone the repository |

**Hardware:** Mistral 7B requires at least **8 GB RAM** on the machine running Ollama.

---

## Setup and Installation

### Step 1 — Clone the Repository

```bash
git clone https://github.com/Hetgandhi25/rag-hr-chatbot-teams.git
cd rag-hr-chatbot-teams/RAG_Code
```

### Step 2 — Create and Activate a Virtual Environment

```bash
# Create the virtual environment
python -m venv venv

# Activate — Linux / Mac
source venv/bin/activate

# Activate — Windows (Command Prompt)
venv\Scripts\activate.bat

# Activate — Windows (PowerShell)
venv\Scripts\Activate.ps1
```

### Step 3 — Install Python Dependencies

```bash
pip install -r requirements.txt
```

> If you get errors on `faiss-cpu` or `sentence-transformers`, make sure you are using Python 3.10 or 3.11. Python 3.12+ may have compatibility issues with some packages.

### Step 4 — Add Your HR Policy Documents

Place all HR policy files inside the `data/` folder. The system automatically discovers and ingests all supported formats:

```
RAG_Code/data/
├── hr_leave_policy.pdf
├── travel_expense_policy.docx
├── employee_handbook.pdf
├── holidays.xlsx
└── ...
```

Supported formats: `.pdf` `.docx` `.csv` `.xlsx` `.txt` `.json`

### Step 5 — Pull and Start the Mistral Model via Ollama

```bash
# Pull Mistral 7B (only needed once — downloads ~4 GB)
ollama pull mistral

# Verify it downloaded correctly
ollama list
```

Ollama must be running in the background before you start the bot server. It listens on `http://127.0.0.1:11434` by default.

### Step 6 — Configure Azure Bot Service Credentials

Open `config.py` and fill in your Azure Bot registration details:

```python
# config.py
class DefaultConfig:
    PORT         = 3978
    APP_ID       = "your-microsoft-app-id-here"
    APP_PASSWORD = "your-microsoft-app-password-here"
    APP_TYPE     = "MultiTenant"
    APP_TENANTID = "your-tenant-id-here"
```

Also update the same three values inside the `CONFIG` dictionary at the top of `teams_server.py`.

> **How to get these:** Go to [portal.azure.com](https://portal.azure.com) → Azure Bot → your bot resource → Configuration. Create a new client secret under App Registrations if you do not have a password yet.

---

## Running the Project

The system requires **three terminals** running simultaneously.

### Terminal 1 — Start the Mistral LLM (Ollama)

```bash
ollama run mistral
```

Leave this running. Ollama will serve the model at `http://127.0.0.1:11434`.

### Terminal 2 — Start the Teams Bot Server

```bash
# Make sure your virtual environment is activated first
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate.bat       # Windows

python teams_server.py
```

**What happens on first run:**
- The system detects no FAISS index exists
- Loads all documents from `data/`
- Chunks, embeds, and indexes everything into `faiss_store/`
- Starts the aiohttp server on port `3978`

**On subsequent runs:**
- Loads the existing FAISS index from disk instantly (no re-indexing)
- Server starts in seconds

Expected output when ready:
```
[INFO] Found existing vector store in 'faiss_store'. Loading...
[INFO] Connecting to Local Ollama Model: mistral...
[INFO] Ollama initialized successfully: mistral
Bot running on http://0.0.0.0:3978
```

### Terminal 3 — Start the ngrok Tunnel

```bash
python tunnel.py
```

Copy the printed HTTPS URL. It looks like:

```
=================================================
  COPY THIS URL:  https://abc123.ngrok.io
=================================================
```

---

## Connecting to Microsoft Teams

### Step 7 — Register the ngrok URL in Azure Bot Service

1. Go to [portal.azure.com](https://portal.azure.com)
2. Navigate to your **Azure Bot** resource
3. Click **Configuration** in the left sidebar
4. Set **Messaging Endpoint** to:
   ```
   https://abc123.ngrok.io/api/messages
   ```
   *(replace `abc123.ngrok.io` with your actual ngrok URL from Terminal 3)*
5. Click **Apply / Save**

### Step 8 — Sideload the Bot into Microsoft Teams

1. Open **Microsoft Teams**
2. Click **Apps** in the left sidebar
3. Click **Manage your apps** → **Upload an app**
4. Select **Upload a custom app**
5. Choose the `manifest.json` file from the `RAG_Code/` folder
6. Click **Add** to install the bot

The bot will now appear in your Teams chat list. Any employee in your organization can find and message it directly.

> **Important:** ngrok generates a new URL every time `tunnel.py` is restarted. Repeat Step 7 each time you restart the tunnel.

---

## Testing Locally Without Teams

To test the full RAG pipeline directly in the terminal without setting up Teams or ngrok:

```bash
python app.py
```

```
---------------------------------------------------------
RAG System Ready! (Type 'exit', 'quit', or 'q' to stop)
---------------------------------------------------------

Enter your Question: what is the leave policy?

>> Answer:
Employees are entitled to 12 Casual Leave days per year...
```

---

## Inspecting Chat History

To view all conversations stored in the SQLite database:

```bash
python check_db.py
```

Sample output:
```
Total Messages: 24
--------------------------------------------------
ID    Session          Role       Message
--------------------------------------------------
1     conv_abc123      User       what is leave policy?
2     conv_abc123      Assistant  Employees are entitled to...
```

---

## Rebuilding the Vector Index

If you add, update, or remove documents from the `data/` folder, delete the existing FAISS index and restart the server. It will rebuild automatically on the next startup:

```bash
# Linux / Mac
rm -rf faiss_store/

# Windows
rmdir /s /q faiss_store

# Then restart the server — index rebuilds automatically
python teams_server.py
```

---

## How It Works

```
Employee (Teams)
      │
      ▼
Azure Bot Service  ──HTTPS POST──►  ngrok tunnel
                                          │
                                          ▼
                                   teams_server.py  (aiohttp :3978)
                                          │
                                          ▼
                                       bot.py  (ActivityHandler)
                                    ┌────┴────┐
                                    │         │
                               memory.py   search.py
                              (SQLite)         │
                                         ┌────┴────────┐
                                         │             │
                                  vectorstore.py    Ollama
                                  (FAISS query)   (Mistral 7B)
                                         │
                                  (first run only)
                                    data_loader.py
                                    embedding.py
```

**Query flow step by step:**
1. Employee sends a message in Teams
2. Azure routes it as an HTTPS POST to the ngrok URL
3. `teams_server.py` verifies the JWT Authorization header and passes the activity to `bot.py`
4. `bot.py` checks session timeout and retrieves conversation history from SQLite
5. If it is a follow-up question (contains "it", "that", "this"), the LLM rewrites it as a standalone search query
6. The rewritten query is embedded using `all-MiniLM-L6-v2` and searched against the FAISS index
7. Top-5 matching document chunks are assembled as context
8. Mistral 7B generates a grounded answer from the context at `temperature=0.1`
9. The answer is saved to SQLite and sent back to the employee in Teams

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ollama: command not found` | Install Ollama from [ollama.com/download](https://ollama.com/download) and restart your terminal |
| `Connection refused` on port 11434 | Run `ollama run mistral` in Terminal 1 before starting `teams_server.py` |
| Bot not responding in Teams | Check that the ngrok URL in Azure Bot Service matches the currently running tunnel URL |
| `faiss-cpu` install fails | Try `pip install faiss-cpu --no-cache-dir` or switch to Python 3.10 / 3.11 |
| Index rebuilds on every restart | Make sure the `faiss_store/` folder is not deleted between runs |
| Teams shows bot as unreachable | Restart `tunnel.py`, copy the new URL, and update Azure Bot Service messaging endpoint |
| `JSONLoader` parse error | Ensure JSON files are valid — run `python -m json.tool yourfile.json` to validate |
| `ModuleNotFoundError: src` | Run all commands from inside the `RAG_Code/` directory |

---

## Built With

- [LangChain](https://www.langchain.com/) — Document loaders and text splitters
- [SentenceTransformers](https://www.sbert.net/) — `all-MiniLM-L6-v2` local embedding model
- [FAISS](https://github.com/facebookresearch/faiss) — Vector similarity search (IndexFlatL2)
- [Ollama](https://ollama.com/) — Local LLM runtime serving Mistral 7B
- [Microsoft Bot Framework SDK](https://github.com/microsoft/botbuilder-python) — Teams bot integration
- [aiohttp](https://docs.aiohttp.org/) — Async HTTP server for the bot endpoint
- [pyngrok](https://pyngrok.readthedocs.io/) — Python wrapper for ngrok tunneling
- [SQLite](https://www.sqlite.org/) — Persistent conversation memory storage

---

## Author

**Het Gandhi** — [GitHub](https://github.com/Hetgandhi25) · [LinkedIn](https://www.linkedin.com/in/het-gandhi-141462255/)

Organization: Ishan Technologies · April 2025
