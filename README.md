# StudyForge — Exam Revision Assistant

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your API key**  
   Copy `.env` and add your Groq key (free at https://console.groq.com):
   ```
   GROQ_API_KEY=gsk_your_key_here
   ```

3. **Run**
   ```bash
   streamlit run app.py
   ```

## Features
- 📅 AI revision plan (1–7 days)
- 🃏 Flashcards with shuffle + CSV export
- 🎯 MCQ quiz with scoring & explanations
- 💬 Chat grounded in your uploaded notes

## Notes
- API key is loaded from `.env` — never enters the UI
- Supports PDF and TXT files
