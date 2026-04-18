# LLM File Assistant

A Python project that gives an LLM (GPT-4o) the ability to interact with your file system using **function calling / tool use**. The LLM autonomously decides which tool to call based on natural language queries.

---

## What It Does

You ask questions like:

- *"Read all resumes in the resumes folder"*
- *"Find resumes mentioning Python experience"*
- *"Create a summary file for resume_john_doe.txt"*

The LLM figures out which tool to use, calls it, reads the result, and responds — all on its own.

---

## Project Structure

```
llm_file_assistant/
├── fs_tools.py              # Core file system tools (no LLM)
├── llm_file_assistant.py    # Agentic loop with OpenAI function calling
├── resumes/                 # Sample resume files
├── requirements.txt
├── .env                     # Your API key (not committed)
├── .gitignore
└── README.md
```

---

## Tools Available to the LLM

| Tool | Signature | Description |
|------|-----------|-------------|
| `read_file` | `(filepath: str) → dict` | Reads PDF, TXT, or DOCX files and returns content + metadata |
| `list_files` | `(directory: str, extension: str = None) → list` | Lists files in a directory, optionally filtered by type |
| `write_file` | `(filepath: str, content: str) → dict` | Writes content to a file, creates directories if needed |
| `search_in_file` | `(filepath: str, keyword: str) → dict` | Searches for a keyword with surrounding context |

---

## How It Works

```
User Query
    ↓
GPT-4o (receives tool schemas)
    ↓
Tool Call Decision  (e.g. list_files, read_file)
    ↓
fs_tools.py executes the function locally
    ↓
Result sent back to GPT-4o
    ↓
GPT-4o reasons and responds (or calls another tool)
```

This loop continues until the LLM has enough information to give a final answer.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/llm_file_assistant.git
cd llm_file_assistant
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your OpenAI API key

```bash
cp .env
```

Open `.env` and fill in your key:

```
OPENAI_API_KEY=your_key_here
```

---

## Usage

Run the assistant:

```bash
python llm_file_assistant.py
```

To ask your own queries, edit the bottom of `llm_file_assistant.py`:

```python
run_assistant("Find resumes mentioning Machine Learning")
run_assistant("List all PDF files in the resumes folder")
run_assistant("Write a summary of all candidates to output/summary.txt")
```

---

## Example Output

```
==================================================
User: Find resumes mentioning Python experience
==================================================

[Tool Call] list_files({'directory': 'resumes'})
[Tool Result] [{"filename": "resume_john_doe.txt", ...}, ...]

[Tool Call] search_in_file({'filepath': 'resumes/resume_john_doe.txt', 'keyword': 'Python'})
[Tool Result] {"match_count": 1, "matches": [...]}

[Tool Call] search_in_file({'filepath': 'resumes/resume_jane_smith.txt', 'keyword': 'Python'})
[Tool Result] {"match_count": 1, "matches": [...]}

Assistant: Both John Doe and Jane Smith mention Python in their resumes.
```

---

## Dependencies

- `openai` — GPT-4o API and function calling
- `pdfplumber` — PDF text extraction
- `python-docx` — DOCX reading and parsing
- `python-dotenv` — Environment variable management

---

## Learning Objectives Covered

- LLM function calling and tool use
- Structured tool interfaces with JSON schemas
- File I/O operations across PDF, TXT, and DOCX formats
- Agentic loop design — LLM drives the execution flow

---
