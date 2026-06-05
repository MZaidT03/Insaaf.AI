# Insaaf.AI

Insaaf.AI is a Flask-based legal assistant that answers questions from a curated dataset and provides document templates.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env` file in the project root and add your API configuration (this file is already git-ignored):
   ```env
   API_ROUTE=/chat
   GROQ_API_KEY=your_groq_api_key
   ```
   - Update `API_ROUTE` to match your backend API endpoint (local or deployed).
   - Create a Groq API key from https://console.groq.com and set it as `GROQ_API_KEY`.

3. Run the app:
   ```bash
   python app.py
   ```

4. Open `http://localhost:5000` in your browser.
