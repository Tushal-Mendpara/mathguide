# MathGuide

MathGuide is a local maths desk for CBSE and GSEB, Standards 6 to 10. It keeps chapter notes, a textbook reader, a graph board, practice tests, and a syllabus tutor on your own computer.

The app has two parts:

- `frontend` is the React page you open in the browser.
- `backend` is the API, the database, and the tutor.

Textbooks, the database, and the model API key are not in this repository. You add those on your machine.

## What you need

- Python 3.11 or newer
- Node.js 20 or newer

## Run the API

From the project folder:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The API is at http://127.0.0.1:8000. A check is available at http://127.0.0.1:8000/api/health.

The first start creates `backend/data/mathguide.db` and an admin account:

- Email: `admin@mathguide.local`
- Password: `admin123`

Leave this terminal open.

## Run the page

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. The page sends API calls to the backend on port 8000.

## Connect the model

Notes, practice questions, and tutor answers use an open model. Groq is the default.

1. Log in as the admin.
2. Open the textbook library.
3. Paste the API key and choose the model.
4. Save.

You can also put the key in `backend/.env` before starting the API:

```bash
MATHGUIDE_LLM_PROVIDER=groq
GROQ_API_KEY=your-key-here
GROQ_MODEL=openai/gpt-oss-120b
```

Gemini and OpenAI are listed in `backend/.env.example`. The key stays in `backend/.env` on your machine.

## Add a textbook

Log in as the admin, choose the board and standard, and upload that class textbook as a PDF. The file is stored in `backend/data/textbooks/`. After a book is uploaded, chapter notes and new practice questions are written from that book.

Students sign up from the login page, add a class, and then use the desk, textbook, graph, practice, and tutor pages.

## Stop

Press `Ctrl+C` in both terminals. To start again later, use the same two commands:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

```bash
cd frontend
npm run dev
```
