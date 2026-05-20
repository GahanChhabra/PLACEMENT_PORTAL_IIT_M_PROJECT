# 🎓 Placement Portal

A web-based college placement management system built with **Flask** and **SQLite**. It supports three roles — **Student**, **Company**, and **Admin** — each with their own dashboard and workflows.

---

## Features

**Students**
- Register and log in
- Edit profile and upload resume (PDF)
- Browse approved placement drives
- Apply to drives and track application status

**Companies**
- Register and log in (requires admin approval)
- Post placement drives (job title, description, eligibility, deadline)
- View student applications and accept/reject them
- Delete their own drives

**Admin**
- Auto-created on first run (`username: admin`, `password: admin`)
- Approve or reject company registrations
- Approve or reject placement drives
- View and manage all students, companies, applications, and drives
- Toggle student active/blacklist status
- Search students by name, ID, or contact

---

## Tech Stack

| Layer      | Technology              |
|------------|-------------------------|
| Backend    | Python, Flask           |
| Database   | SQLite via Flask-SQLAlchemy |
| Frontend   | Jinja2 templates (HTML) |
| File Upload | Werkzeug                |

---

## Project Structure

```
placement_portal/
│
├── app.py                   # Main application — routes, models, config
├── requirements.txt         # Python dependencies
│
├── static/
│   └── resumes/             # Uploaded student resumes (auto-created)
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── company_register.html
│   ├── student_dashboard.html
│   ├── student_edit_profile.html
│   ├── student_upload_resume.html
│   ├── student_application.html
│   ├── company_dashboard.html
│   ├── company_drives.html
│   ├── company_applications.html
│   ├── admin_dashboard.html
│   ├── admin_companies.html
│   ├── admin_students.html
│   ├── admin_drives.html
│   └── admin_applications.html
│
└── instance/
    └── placement_portal.db  # SQLite database (auto-created on first run)
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd placement_portal
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

The app starts on **http://localhost:8000**

> On first run, the SQLite database and all tables are created automatically. A default admin account is also seeded.

---

## Default Admin Credentials

| Field    | Value   |
|----------|---------|
| Username | `admin` |
| Password | `admin` |

> ⚠️ Change these credentials before deploying to production.

---

## User Flows

### Student
1. Go to `/register` → fill in username, password, name, student ID, contact
2. Log in at `/login`
3. Browse drives at **Student Applications** and apply
4. Track status (Applied / Shortlisted / Rejected) from the same page

### Company
1. Go to `/company_register` → fill in details
2. Wait for **admin approval** before logging in
3. Post drives via **My Drives**
4. Review applications and update their status

### Admin
1. Log in with admin credentials at `/login`
2. Approve companies under **Companies**
3. Approve drives under **Drives**
4. Monitor everything from the **Admin Dashboard**

---

## Security Notes

- Passwords are stored in plain text — use `werkzeug.security` (`generate_password_hash` / `check_password_hash`) before deploying publicly.
- The `SECRET_KEY` in `app.py` should be replaced with a secure random value in production.
- File uploads are saved to `static/resumes/` — validate file types in production to prevent malicious uploads.

---

## License

This project is open source and free to use for educational purposes.
