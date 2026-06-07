# 📝 Notes Management System

A full-featured notes management web app built with **Flask** and **MySQL**.

## Features
- User Registration & Login with hashed passwords
- Add, View, Edit, Delete notes
- Search notes by title or content
- Forgot Password with email reset link
- Contact form with email notification
- Session-based authentication

## Tech Stack
- Python, Flask
- MySQL, PyMySQL
- Bootstrap 5
- Werkzeug (password hashing)
- itsdangerous (secure tokens)
- Gmail SMTP (email)

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/your-username/notes-management.git
cd notes-management
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create MySQL database
```sql
CREATE DATABASE notes_manage;
USE notes_manage;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    user_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### 5. Configure app.py
Open `app.py` and update:
- `password` in `get_db_connection()` → your MySQL password
- `SENDER_EMAIL` → your Gmail address
- `SENDER_PASSWORD` → your Gmail App Password
- `RECEIVER_EMAIL` → your Gmail address

### 6. Run the app
```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Gmail App Password Setup
1. Go to Google Account → Security
2. Enable 2-Step Verification
3. Search "App Passwords" → Generate one for "Mail"
4. Paste that 16-character password into `SENDER_PASSWORD`
