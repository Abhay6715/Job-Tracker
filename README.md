# Job Tracker

A web application to track and manage job applications. Built using **React, Django REST Framework, and PostgreSQL**.

## Run Locally

### Backend (Terminal 1)

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend (Terminal 2)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Features

- User accounts with token authentication
- Job application tracking
- Company management
- Interview round tracking
- Application status filtering
- Raw SQL summary

## Run Tests

```powershell
python manage.py test tracker
```

## Database Structure

- User → Applications (one-to-many)
- Company → Applications (one-to-many)
- Application → Interview Rounds (one-to-many)

## Deployment

1. Push the project to GitHub.
2. Create a PostgreSQL database using Render or Neon.
3. Deploy the backend on Render:
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt && python manage.py migrate`
   - Start command: `gunicorn config.wsgi`
   - Environment variables:
     - `DATABASE_URL`
     - `SECRET_KEY`
     - `DEBUG=False`
     - `ALLOWED_HOSTS` (backend domain)
     - `FRONTEND_URL` (frontend URL, without trailing slash)
4. Deploy the frontend on Vercel or Netlify:
   - Root directory: `frontend`
   - Environment variable: `VITE_API_URL` (backend URL, without trailing slash)
