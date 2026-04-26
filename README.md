# StudyForge — Exam Revision Assistant

StudyForge is a premium AI-powered study platform that turns your notes into structured knowledge. Upload a PDF or TXT file and instantly generate revision plans, flashcards, quizzes, and chat with your material.

## 🏗️ Architecture Overview

The project follows a modern **Frontend-Backend separation** architecture:

- **Backend**: FastAPI (Python)
  - PDF/TXT processing
  - LLM Integration (Groq Llama 3)
  - RESTful API endpoints
  - Automated tests with Pytest
- **Frontend**: React (Vite)
  - Component-based UI
  - State-driven architecture
  - Premium Dark Theme with Vanilla CSS
  - Responsive design

## 🚀 Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+
- Groq API Key (Get one free at https://console.groq.com)

### 1. Backend Setup
```bash
cd backend
# Create a virtual environment (optional)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure Environment
# Add your GROQ_API_KEY to the .env file in the root directory
# GROQ_API_KEY=gsk_your_key_here

# Run the server
uvicorn main:app --reload
```

### 2. Frontend Setup
```bash
cd frontend
# Install dependencies
npm install

# Run the development server
npm run dev
```

The app will be available at `http://localhost:5173`.

## 🛠️ Features
- **📅 AI Revision Plan**: Multi-day study schedules tailored to your material.
- **🃏 Smart Flashcards**: Active recall cards with shuffle and CSV export.
- **🎯 MCQ Quiz**: Challenge yourself with scoring and detailed explanations.
- **💬 Study Chat**: Ask questions grounded in your uploaded notes.

## 🧪 Testing
Run backend tests using:
```bash
cd backend
pytest
```

## 📚 Documentation

Detailed documentation is available in the `docs/` folder:

- [**Architecture Overview**](./docs/architecture_overview.md): Technical details of the frontend and backend.
- [**API Documentation**](./docs/api_docs.md): Detailed info on the REST endpoints.
- [**Setup & Troubleshooting**](./docs/setup_guide.md): Installation and common fixes.
- [**User Guide**](./docs/user_guide.md): How to use the application effectively.

## 📁 Repository Structure
```
exam-app/
├── backend/            # FastAPI Backend
│   ├── services/       # Core business logic (LLM, PDF)
│   ├── tests/          # Automated tests
│   └── main.py         # API entry point
├── frontend/           # React Frontend
│   ├── src/
│   │   ├── components/ # Modular UI components
│   │   └── services/   # API communication
│   └── index.html
├── docs/               # Detailed Documentation
├── .env                # API Keys
└── README.md           # Quick Start Documentation
```
