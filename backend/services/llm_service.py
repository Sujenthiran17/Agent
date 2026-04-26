import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_MODEL = "llama-3.3-70b-versatile"


def _get_client() -> Groq:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")
    return Groq(api_key=api_key)


def _generate(prompt: str) -> str:
    response = _get_client().chat.completions.create(
        model=_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=4096,
    )
    return response.choices[0].message.content


def _extract_json(text: str):
    text = text.strip()
    match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
    if match:
        json_str = match.group(1)
        try:
            data = json.loads(json_str)
            if isinstance(data, dict):
                return [data]
            return data
        except json.JSONDecodeError:
            json_str = re.sub(r'```(?:json)?', '', json_str).replace('```', '').strip()
            try:
                data = json.loads(json_str)
                if isinstance(data, dict):
                    return [data]
                return data
            except json.JSONDecodeError:
                return []
    return []


def check_api_key() -> bool:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    return bool(key) and key != "your_groq_api_key_here"


def generate_revision_plan(text: str, num_days: int = 3, focus_area: str = "") -> str:
    focus = f"\nFocus especially on: {focus_area}" if focus_area else ""
    prompt = f"""You are an expert study coach.
Analyze the study material below and create a high-impact {num_days}-day revision plan.{focus}

USE MARKDOWN HEADERS AND BULLETS.
For EACH day provide:
## Day X: [Theme]
### 🎯 Learning Goals
- Topic 1 (estimated duration)
### 💡 Core Concepts
- Concept: Quick summary
### 🛠️ Active Recall Strategy
- Specific technique and how to apply it.
### ❓ Self-Evaluation
- A high-level question to verify mastery.
---

STUDY MATERIAL:
{text[:15000]}

Plan:"""
    return _generate(prompt)


def generate_flashcards(text: str, num_cards: int = 10) -> list[dict]:
    prompt = f"""Create {num_cards} high-quality study flashcards from the text below.
Focus on the most important definitions, processes, and relationships.

REQUIRED FORMAT: A JSON array of objects. NO OTHER TEXT.
[
  {{"topic": "...", "question": "...", "answer": "..."}}
]

STUDY MATERIAL:
{text[:15000]}

JSON Array:"""
    return _extract_json(_generate(prompt))


def generate_quiz(text: str, num_questions: int = 5, difficulty: str = "Medium") -> list[dict]:
    prompt = f"""Create a {difficulty} difficulty MCQ quiz with {num_questions} questions.

REQUIRED FORMAT: A JSON array of objects. NO OTHER TEXT.
[
  {{
    "question": "...",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "correct": "A) ...",
    "explanation": "..."
  }}
]

STUDY MATERIAL:
{text[:12000]}

JSON array:"""
    return _extract_json(_generate(prompt))


def chat_with_notes(text: str, question: str, history: list[dict]) -> str:
    messages = [
        {
            "role": "system",
            "content": f"""You are a knowledgeable and friendly study assistant.
Answer questions based ONLY on the provided study material.
- Be concise but thorough.
- If the answer is NOT in the material, say so clearly.
- Format key terms in **bold**.

STUDY MATERIAL:
{text[:10000]}""",
        }
    ]
    for msg in history[-6:]:
        messages.append({"role": msg.get("role", "user"), "content": msg.get("content", "")})
    messages.append({"role": "user", "content": question})

    response = _get_client().chat.completions.create(
        model=_MODEL,
        messages=messages,
        temperature=0.6,
        max_tokens=1024,
    )
    return response.choices[0].message.content
