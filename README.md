# Career Pilot

A Streamlit web app that analyzes resumes, matches job descriptions, identifies skill gaps, recommends courses, builds learning roadmaps, generates interview questions, and answers questions from uploaded study PDFs using **RAG** (Retrieval-Augmented Generation).

## Features

| Module | Description |
|--------|-------------|
| Resume Analysis | Extract skills, education, projects, certifications |
| Job Matching | Match score, missing skills, ATS keywords |
| ATS Score | Resume compatibility score vs job |
| Skill Gap | Missing skills ranked by priority |
| Course Recommendations | YouTube, Coursera, Udemy suggestions |
| Learning Roadmap | 1 / 3 / 6 month study plan |
| Interview Prep | Role-specific questions by level |
| PDF Chatbot (RAG) | Q&A over uploaded study materials |

## Architecture

```
User
  │
  ▼
Streamlit Web App (app.py)
  │
  ├─ Resume Parser (PyMuPDF, python-docx)
  ├─ PDF Knowledge Base
  │     └─ SentenceTransformer → FAISS
  │
  └─ Google Gemini API
        └─ Analysis, matching, recommendations, RAG answers
```

## Tech stack

- **UI:** Streamlit
- **LLM:** Google Gemini (free tier via AI Studio)
- **PDF:** PyMuPDF
- **RAG:** sentence-transformers (`all-MiniLM-L6-v2`) + FAISS
- **DOCX:** python-docx

## Setup

### 1. Clone and create virtual environment

```bash
cd "multimodel ai carrer"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. API key

1. Get a free key: [Google AI Studio](https://aistudio.google.com/apikey)
2. Copy `.env.example` to `.env`
3. Set `GEMINI_API_KEY=your_key_here`

### 3. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Usage

1. **Home** — Upload resume (PDF/DOCX), job description, and study PDFs. Click **Build knowledge base** for RAG.
2. **Resume** — Run AI resume analysis.
3. **ATS Score** — Get ATS compatibility score.
4. **Job Match** — Compare resume vs job description.
5. **Skill Gap** — Enter target role and analyze gaps.
6. **Courses** — Get course recommendations for skills.
7. **Roadmap** — Generate a learning plan.
8. **Interview** — Generate practice questions.
9. **Study Q&A** — Chat with your uploaded PDFs.

## Project structure

```
├── app.py                 # Streamlit dashboard
├── requirements.txt
├── .env.example
├── README.md
├── data/uploads/          # Optional local uploads
└── src/
    ├── config.py
    ├── llm_client.py      # Gemini wrapper
    ├── resume_parser.py
    ├── resume_analyzer.py
    ├── job_matcher.py
    ├── skill_gap.py
    ├── course_recommender.py
    ├── roadmap_generator.py
    ├── interview_questions.py
    ├── ats_scorer.py
    └── rag_chatbot.py     # FAISS + embeddings
```

## Deploy (Streamlit Community Cloud)

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Connect the repo; set `GEMINI_API_KEY` in **Secrets**.
4. Main file: `app.py`

## Resume project highlights

- Generative AI + NLP + recommendation-style outputs
- RAG pipeline with vector search
- Full-stack web UI
- Deployable on Streamlit Cloud

## License

MIT — use freely for learning and portfolio projects.

"C:\Users\aarth\OneDrive\Pictures\Screenshots\Screenshot 2026-06-13 161648.png"








