# TaskFlow — Task Manager

A browser-based Task Manager with a Python Flask backend.

## Project Structure
```
task_manager_project/
├── app.py          # Python Flask backend (API)
├── index.html      # Frontend (open in browser)
├── requirements.txt
└── README.md
```

## Setup & Run

### Step 1 — Install dependencies
```
pip install -r requirements.txt
```

### Step 2 — Start the backend
```
python app.py
```
Server runs at: http://127.0.0.1:5000

### Step 3 — Open the frontend
Open `index.html` in your browser (double-click it).

## Data Storage
- `users.json` — created automatically, stores hashed credentials
- `tasks.json` — created automatically, stores tasks per user

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/register | Register new user |
| POST | /api/login | Login |
| POST | /api/logout | Logout |
| GET | /api/me | Get logged-in user |
| GET | /api/tasks | Get all tasks for user |
| POST | /api/tasks | Add a new task |
| PATCH | /api/tasks/:id/complete | Toggle task completion |
| DELETE | /api/tasks/:id | Delete a task |
