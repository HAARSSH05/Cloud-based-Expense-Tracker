
# Cloud-Based Personal Expense Tracker (Local Demo)

A **no-cloud-account-needed** project you can run in **VS Code** using **Python + Flask + SQLite**.  
It simulates a hosted cloud app locally and covers: **auth, CRUD API, charts, CSV export, and architecture mapping to cloud**.

## ✨ Features
- Register / Login (hashed passwords)
- Add expenses (date, category, amount, note)
- Filter, list, and visualize spending (Chart.js pie + line chart)
- Export CSV report
- Clean UI (dark theme), simple codebase

---

## 🧰 Prerequisites
- Python 3.10+
- VS Code (recommended)
- Git (for GitHub)
- Windows/Mac/Linux

---

## 🚀 Run Locally (Step-by-Step)
```bash
# 1) Clone or download this repo
# If you downloaded a ZIP, extract it and cd into the folder
cd expense-tracker-flask

# 2) (Optional but recommended) create a virtualenv
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 3) Install dependencies
pip install -r requirements.txt

# 4) Run the app
python app.py

# The server runs at http://127.0.0.1:5000
```

Open the link in your browser. Register a new account, then login and start adding expenses.

> The SQLite database `expense_tracker.db` will be created automatically on first run.

---

## 🗂 Project Structure
```
expense-tracker-flask/
├─ app.py
├─ requirements.txt
├─ .gitignore
├─ templates/
│  ├─ base.html
│  ├─ login.html
│  ├─ register.html
│  └─ dashboard.html
└─ static/
   ├─ styles.css
   └─ app.js
```

---

## 📊 What to Show in Your Viva/Assignment
- **Architecture:** Browser (frontend) → Flask API (backend) → SQLite (DB)
- **Cloud Mapping:**  
  - SQLite → would be **AWS RDS** or **Cloud SQL/Firestore** in real cloud  
  - Flask on localhost → would be **AWS Lambda + API Gateway** or **Cloud Run**  
  - CSV export → would be stored to **S3 / Cloud Storage**  
  - Auth (sessions) → would be **Cognito / Firebase Auth**  
- **Scalability:** Containerize with Docker and run multiple instances behind a load balancer in real cloud.
- **Security:** Hashed passwords, sessions, input validation.

---

## ⬆️ Push to GitHub (Step-by-Step)
```bash
# From inside the project folder
git init
git add .
git commit -m "Initial commit: Expense Tracker (Flask + SQLite)"
# Create a new repo on GitHub (empty), then copy its URL and run:
git branch -M main
git remote add origin https://github.com/<your-username>/expense-tracker-flask.git
git push -u origin main
```

> Tip: Add a description & screenshots to your GitHub README. You can capture: login, add expense form, charts, export CSV download.

---

## 🧪 Sample Test Data (Optional)
To quickly see charts, add a few expenses:
- 2025-08-01, Food, 120, "Lunch"
- 2025-08-02, Transport, 80, "Bus"
- 2025-08-05, Shopping, 600, "T-shirt"
- 2025-08-10, Bills, 1100, "Electricity"
- 2025-08-12, Health, 300, "Medicine"

---

## 🛡 Notes
- This is a **local** demo deliberately kept simple to avoid any cloud account.
- For real deployment, set a strong `SECRET_KEY` environment variable.
- Use a stronger DB (PostgreSQL/MySQL) and cloud auth/storage when moving to the cloud.

---

## 🧭 Next Steps (Optional Extras)
- Edit/Delete expense endpoints
- Category management
- Monthly budgets & alerts
- Import from CSV
- Dockerfile + Gunicorn
```Dockerfile
# Example minimal Dockerfile (optional)
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PORT=5000
CMD ["python", "app.py"]
```
