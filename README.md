# Insaaf.AI

Flask-based legal Q&A assistant with downloadable document templates.

## Prerequisites

- Python 3.8+

## Setup

1. Create and activate a virtual environment:
   - macOS/Linux: `python -m venv .venv && source .venv/bin/activate`
   - Windows: `python -m venv .venv && .venv\\Scripts\\activate`
2. Install dependencies:
   - `pip install -r requirements.txt`

## Run the app

```bash
python app.py
```

The app starts on http://127.0.0.1:5000.

## Usage

1. Register a new account.
2. Log in.
3. Ask questions or download/preview templates.

## Data

- Q&A content and template metadata live in `data/dataset.json`.
- Template PDF files referenced in the dataset are stored under `data/`.
