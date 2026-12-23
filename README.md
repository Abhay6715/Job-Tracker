# Job tracker

Track job applications. React + Django REST Framework + SQL.

## Run it
Backend (terminal 1):

    cd backend
    python -m venv venv
    source venv/bin/activate      # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

Frontend (terminal 2):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## Features
Accounts with token login, applications, interview rounds, status filter,
raw SQL summary, and an LLM job description reader (structured JSON output).

The reader needs `ANTHROPIC_API_KEY` set for the backend (paid API).
Run tests with `python manage.py test tracker`.

## Tables
User 1-many Application, Company 1-many Application, Application 1-many InterviewRound.

## Deploy
1. Push to GitHub.
2. Database: create a PostgreSQL database (Render or Neon).
3. Backend (Render web service, root `backend`):
   - Build: `pip install -r requirements.txt && python manage.py migrate`
   - Start: `gunicorn config.wsgi`
   - Variables: `DATABASE_URL`, `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS` (backend domain), `FRONTEND_URL` (frontend URL, no trailing slash), `ANTHROPIC_API_KEY`
4. Frontend (Vercel or Netlify, root `frontend`): set `VITE_API_URL` to the backend URL, no trailing slash.

