from flask import Flask, request, jsonify, session, send_from_directory
from flask_cors import CORS
import json
import os
import hashlib
from datetime import datetime
from functools import wraps

app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = "taskflow_secret_key_2024"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_HTTPONLY'] = True
CORS(app, supports_credentials=True, origins=["http://127.0.0.1:5000", "http://localhost:5000"])

USERS_FILE = "users.json"
TASKS_FILE = "tasks.json"


# ── SERVE FRONTEND ────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


# ── FILE HELPERS ──────────────────────────────────────────────

def load_json(filename):
    if not os.path.exists(filename):
        return {}
    with open(filename, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)


# ── PASSWORD HASHING ──────────────────────────────────────────

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ── AUTH DECORATOR ────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session:
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        return f(*args, **kwargs)
    return decorated


# ── AUTH ROUTES ───────────────────────────────────────────────

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or len(username) < 3:
        return jsonify({"error": "Username must be at least 3 characters."}), 400
    if not password or len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters."}), 400

    users = load_json(USERS_FILE)
    if username in users:
        return jsonify({"error": "Username already exists."}), 409

    users[username] = {
        "password_hash": hash_password(password),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_json(USERS_FILE, users)
    return jsonify({"message": f"Account created for '{username}'."}), 201


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    users = load_json(USERS_FILE)
    user = users.get(username)

    if not user or user['password_hash'] != hash_password(password):
        return jsonify({"error": "Invalid username or password."}), 401

    session['username'] = username
    return jsonify({"message": "Login successful.", "username": username}), 200


@app.route('/api/logout', methods=['POST'])
def logout():
    session.pop('username', None)
    return jsonify({"message": "Logged out."}), 200


@app.route('/api/me', methods=['GET'])
@login_required
def me():
    return jsonify({"username": session['username']}), 200


# ── TASK ROUTES ───────────────────────────────────────────────

def get_user_tasks():
    tasks = load_json(TASKS_FILE)
    return tasks.get(session['username'], [])


def save_user_tasks(user_tasks):
    tasks = load_json(TASKS_FILE)
    tasks[session['username']] = user_tasks
    save_json(TASKS_FILE, tasks)


def next_task_id(user_tasks):
    if not user_tasks:
        return 1
    return max(t['id'] for t in user_tasks) + 1


@app.route('/api/tasks', methods=['GET'])
@login_required
def get_tasks():
    return jsonify(get_user_tasks()), 200


@app.route('/api/tasks', methods=['POST'])
@login_required
def add_task():
    data = request.get_json()
    description = data.get('description', '').strip()

    if not description:
        return jsonify({"error": "Task description cannot be empty."}), 400

    user_tasks = get_user_tasks()
    task = {
        "id": next_task_id(user_tasks),
        "description": description,
        "status": "Pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    user_tasks.append(task)
    save_user_tasks(user_tasks)
    return jsonify({"message": "Task added.", "task": task}), 201


@app.route('/api/tasks/<int:task_id>/complete', methods=['PATCH'])
@login_required
def complete_task(task_id):
    user_tasks = get_user_tasks()
    for task in user_tasks:
        if task['id'] == task_id:
            task['status'] = 'Completed' if task['status'] == 'Pending' else 'Pending'
            save_user_tasks(user_tasks)
            return jsonify({"message": "Task updated.", "task": task}), 200
    return jsonify({"error": "Task not found."}), 404


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    user_tasks = get_user_tasks()
    new_tasks = [t for t in user_tasks if t['id'] != task_id]
    if len(new_tasks) == len(user_tasks):
        return jsonify({"error": "Task not found."}), 404
    save_user_tasks(new_tasks)
    return jsonify({"message": "Task deleted."}), 200


# ── RUN ───────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)
