INTERN ID: CITS6804

#  CampusGuide

A domain-focused student-support chatbot for common college questions — academics, placements, internships, resumes, and project work — with a clean web chat interface, feedback tracking, and a low-confidence fallback so it never pretends to know an answer it doesn't.

![CampusGuide chat](screenshots/chatbot_1.png)
*Main chat interface — quick-question shortcuts and a resume/placement conversation*

![Follow-up conversation](screenshots/chatbot_2.png)
*Feedback controls under each response, and the low-confidence fallback in action*

---

## Features

**Core**
- Domain-trained chatbot covering placements, internships, resumes, projects, exams, interviews, GitHub/portfolio building, certifications, and networking
- ~70 hand-written training pairs with multiple phrasings per topic for better real-world matching
- Confidence-based fallback — below a set similarity threshold, the bot admits uncertainty instead of guessing
- Quick-question shortcut buttons for common topics
- Per-visitor chat history stored in SQLite, scoped by session
- Helpful / Needs improvement feedback on every bot response, saved for later review

**Reliability**
- Trains once on first run only — checks existing trained statement count before retraining, so restarts are instant
- Input validation on chat messages (length limits, empty-message handling)

**Web interface**
- Responsive single-page chat UI, no page reloads
- Clear-chat control to reset a session

---

## Tech stack

| Layer | Tech |
|---|---|
| Backend | Python 3, Flask |
| Chat engine | ChatterBot (BestMatch logic adapter) |
| NLP | spaCy (en_core_web_sm) |
| Database | SQLite, via Flask-SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |

---

## Project structure

chatbot-project/
├── app.py # Flask app, routes, ChatterBot setup and training
├── config.py.example # Example config — copy to config.py and fill in
├── requirements.txt
├── data/
│ └── training_data.json # Domain training pairs (question/response conversations)
├── instance/
│ └── (generated at runtime — chat DB and chatbot DB)
├── templates/
│ └── index.html # Chat page
├── static/
│ ├── css/
│ │ └── style.css
│ └── js/
│ └── chat.js
└── tests/
└── (test suite)

---

## Setup

```bash
git clone https://github.com/p-manasi/Chatbot-Project.git
cd Chatbot-Project
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## Running the app

```bash
python app.py
```
Open http://127.0.0.1:5000 in your browser.

On first run, the bot trains on `data/training_data.json` (takes a few seconds). On later runs, it skips training automatically since the trained data already exists.

---

## Customising the bot

Add or edit question–response pairs in `data/training_data.json`. Each entry is a two-message conversation:
```json
["how do I find an internship", "Create a clear resume, maintain GitHub projects, apply early, and personalise each application."]
```
After editing, delete `instance/chatterbot.sqlite3` and restart the app so it retrains on the updated data.

---

## Known limitations

- **No conversation memory** — ChatterBot answers each message independently, so follow-up questions that rely on earlier context (e.g. "what about for a law student?" after a CS-related question) won't be understood as related.
- Matching is similarity-based, not true language understanding — very unusual phrasings may fall back to the "not certain" response even on covered topics.

## Future improvements
- Context-aware follow-up handling
- Admin view for reviewing low-confidence and unanswered questions
- User authentication and downloadable chat transcripts
- Deployment with a production WSGI server

---

## Author
[Manasi](https://github.com/p-manasi)