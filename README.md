# Nyaya Mitra (न्याय मित्र) - AI Legal Assistant

Nyaya Mitra is a complete AI-powered Legal Assistant web application designed to analyze legal scenarios under Indian Law, summarize legal PDF documents, maintain consultation history, and export records. It utilizes **FastAPI** for its core REST backend, **Streamlit** for a modern professional legal-themed frontend, and **Google Gemini API** for generating neutral, educational, and structured legal analysis.

---

## Folder Structure

```text
AI_Legal_Assistant/
│
├── app.py              # Streamlit Web Application (Frontend)
├── main.py             # FastAPI REST Server (Backend)
├── database.py         # SQLite Database Controller
├── legal_engine.py     # Gemini API integration and Indian Law prompt configuration
├── pdf_processor.py    # PyPDF extraction and ReportLab PDF report writer
├── requirements.txt    # Python dependencies list
├── .env                # Environment configuration credentials (API Key, DB URL)
├── README.md           # Setup and usage documentation (this file)
├── data/               # Directory for user uploaded text/files
├── templates/          # Placeholder folder for HTML templates
├── static/             # Placeholder folder for static assets
└── database/           # Auto-created directory containing SQLite db files
```

---

## Tech Stack & Libraries

- **Python**: Core programming language.
- **FastAPI & Uvicorn**: Backend REST API.
- **Streamlit**: Web interface with dual light/dark mode and responsive layouts.
- **Google Generative AI**: Client integration for Gemini 1.5 models.
- **SQLite**: Local relational database.
- **PyPDF (pypdf)**: High performance PDF reader/extractor.
- **ReportLab**: PDF generator for compiling custom legal reports.
- **Pandas**: Structured dataset management and CSV exporting.

---

## Installation & Setup Instructions

### 1. Prerequisites
Ensure you have **Python 3.9+** and `pip` installed on your machine. You can verify this by running:
```bash
python --version
pip --version
```

### 2. Clone/Copy Project Files
Ensure all the project files (`app.py`, `main.py`, `database.py`, `legal_engine.py`, `pdf_processor.py`, `requirements.txt`, `.env`) are present in your workspace directory:
`c:\Users\MANI RATNAM\OneDrive\Desktop\AI_assistent`

### 3. Install Dependencies
Open your command terminal (PowerShell, Command Prompt, or bash), navigate to the project directory, and run the following command:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Open the `.env` file in the root of the project directory and replace the placeholder text with your actual Google Gemini API Key:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```
*(You can obtain a free API key from the Google AI Studio.)*

---

## Database Schema

The SQLite database is auto-initialized on FastAPI backend startup in a file located at `./database/legal_assistant.db`.

It contains a single table `cases` with the following schema:

| Column Name | Data Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique identifier for each case |
| `query` | `TEXT` | `NOT NULL` | The legal situation or request title entered by user |
| `analysis` | `TEXT` | `NOT NULL` | The AI-generated analysis / summary response |
| `source_pdf` | `TEXT` | `NULL` | Name of the uploaded legal PDF document (if applicable) |
| `doc_summary`| `TEXT` | `NULL` | Subset/slice of text context extracted from the PDF |
| `timestamp` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | Date and time the case was registered |

---

## Running the Application

To run the full application, you will need to start both the **FastAPI Backend Server** and the **Streamlit Web Client**.

### Step 1: Start the FastAPI Backend
In your terminal, run the following command:
```bash
uvicorn main:app --reload --port 8000
```
- This launches the API server at `http://127.0.0.1:8000`.
- The database schema is verified/created upon startup.
- You can inspect the interactive OpenAPI swagger documentation at `http://127.0.0.1:8000/docs`.

### Step 2: Start the Streamlit Frontend
Open a *new* terminal window, navigate to the same project directory, and run:
```bash
streamlit run app.py --server.port 8501
```
- This launches the Web UI dashboard at `http://localhost:8501`.
- It will automatically connect to the FastAPI backend and start working.

---

## Core Features Walkthrough

### 1. Legal Chat Assistant (Home Screen)
- **Natural Language Input**: Describe any civil, criminal, consumer, cyber, family, property, or labor dispute in the text box.
- **Document upload**: Drag & drop any PDF document (e.g. lease, agreement, court order). The app extracts text, feeds it to the AI context, and generates detailed analysis.
- **Response Format**: Output matches Indian law frameworks (IPC/BNS, BNSS, BSA) and displays:
  - Case Summary (facts separate from assumptions)
  - Legal Issues Identified
  - Applicable Laws (sections and statutes)
  - Possible Legal Remedies
  - Recommended Next Steps
  - Important Disclaimer
- **PDF Export**: Click the button to download a beautifully styled PDF of the legal response with official headers.

### 2. Document Summarizer
- Focuses purely on extracting critical contracts terms, obligations, deadlines, and liabilities.
- Explains terms in plain English.
- Saves summarizing records to the local case history.

### 3. Administrative Records Dashboard
- **History Viewer**: Chronological table showing past questions.
- **Search bar**: Filter records by legal keywords (e.g., "vacate", "BNS", "accident").
- **Case Inspector**: Click on any past ID to review full details and download the associated PDF analysis.
- **CSV Export**: Export filtered logs to a spreadsheet format.
- **Delete records**: Clean up history directly from the UI.
