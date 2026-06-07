from flask import Flask, render_template, request, redirect, session, flash, url_for
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = "your_secret_key_here"
serializer = URLSafeTimedSerializer(app.secret_key)

# ─── EMAIL CONFIG (Gmail) ───────────────────────────────────────────────────
SMTP_SERVER    = "smtp.gmail.com"
SMTP_PORT      = 587
SENDER_EMAIL   = "your_email@gmail.com"       # change this
SENDER_PASSWORD = "your_app_password"          # use Gmail App Password
RECEIVER_EMAIL = "your_email@gmail.com"        # change this

# ─── DATABASE CONNECTION ────────────────────────────────────────────────────

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="Shannu@2669",        # change this
        database="notes_manage",
        cursorclass=pymysql.cursors.DictCursor
    )

# ─── HOME ───────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return redirect(url_for('login'))

# ─── REGISTER ───────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']

        if not username or not email or not password:
            flash("All fields are required", "danger")
            return redirect('/register')

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cur  = conn.cursor()

        cur.execute("SELECT * FROM users WHERE username=%s OR email=%s", (username, email))
        existing_user = cur.fetchone()

        if existing_user:
            flash("Username or Email already exists", "danger")
            cur.close()
            conn.close()
            return redirect('/register')

        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password)
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Registration Successful! Please login.", "success")
        return redirect('/login')

    return render_template('register.html')

# ─── LOGIN ───────────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']

        conn = get_db_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id']  = user['id']
            session['username'] = user['username']
            flash("Login Successful!", "success")
            return redirect('/viewall')

        flash("Invalid username or password", "danger")

    return render_template('login.html')

# ─── LOGOUT ──────────────────────────────────────────────────────────────────

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect('/login')

# ─── VIEW ALL NOTES ──────────────────────────────────────────────────────────

@app.route('/viewall')
def viewall():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE user_id=%s ORDER BY created_at DESC", (session['user_id'],))
    notes = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('viewnotes.html', notes=notes)

# ─── VIEW SINGLE NOTE ────────────────────────────────────────────────────────

@app.route('/viewnotes/<int:note_id>')
def viewnotes(note_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE id=%s AND user_id=%s", (note_id, session['user_id']))
    note = cur.fetchone()
    cur.close()
    conn.close()

    if not note:
        flash("Note not found", "danger")
        return redirect('/viewall')

    return render_template('singlenote.html', note=note)

# ─── ADD NOTE ────────────────────────────────────────────────────────────────

@app.route('/addnote', methods=['GET', 'POST'])
def addnote():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        title   = request.form['title']
        content = request.form['content']

        conn = get_db_connection()
        cur  = conn.cursor()
        cur.execute(
            "INSERT INTO notes (title, content, user_id) VALUES (%s, %s, %s)",
            (title, content, session['user_id'])
        )
        conn.commit()
        cur.close()
        conn.close()

        flash("Note added successfully!", "success")
        return redirect('/viewall')

    return render_template('addnote.html')

# ─── UPDATE NOTE ─────────────────────────────────────────────────────────────

@app.route('/updatenote/<int:note_id>', methods=['GET', 'POST'])
def updatenote(note_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur  = conn.cursor()
    cur.execute("SELECT * FROM notes WHERE id=%s AND user_id=%s", (note_id, session['user_id']))
    note = cur.fetchone()

    if not note:
        cur.close()
        conn.close()
        flash("Note not found", "danger")
        return redirect('/viewall')

    if request.method == 'POST':
        title   = request.form['title']
        content = request.form['content']
        cur.execute("UPDATE notes SET title=%s, content=%s WHERE id=%s", (title, content, note_id))
        conn.commit()
        cur.close()
        conn.close()
        flash("Note updated successfully!", "success")
        return redirect('/viewall')

    cur.close()
    conn.close()
    return render_template('updatenote.html', note=note)

# ─── DELETE NOTE ─────────────────────────────────────────────────────────────

@app.route('/deletenote/<int:note_id>', methods=['POST'])
def deletenote(note_id):
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()
    cur  = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id=%s AND user_id=%s", (note_id, session['user_id']))
    conn.commit()
    cur.close()
    conn.close()

    flash("Note deleted successfully!", "info")
    return redirect('/viewall')

# ─── SEARCH ──────────────────────────────────────────────────────────────────

@app.route('/search', methods=['POST'])
def search():
    if 'user_id' not in session:
        return redirect('/login')

    keyword = request.form['keyword']

    conn = get_db_connection()
    cur  = conn.cursor()
    cur.execute(
        "SELECT * FROM notes WHERE user_id=%s AND (title LIKE %s OR content LIKE %s)",
        (session['user_id'], f"%{keyword}%", f"%{keyword}%")
    )
    notes = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('search_results.html', notes=notes, keyword=keyword)

# ─── FORGOT PASSWORD ─────────────────────────────────────────────────────────

@app.route('/forgotpassword', methods=['GET', 'POST'])
def forgotpassword():
    if request.method == 'POST':
        email = request.form['email'].strip()

        conn = get_db_connection()
        cur  = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if not user:
            flash("Email not found", "danger")
            return redirect('/forgotpassword')

        try:
            token      = serializer.dumps(email, salt='reset-password')
            reset_link = url_for('resetpassword', token=token, _external=True)

            body = f"""Hello {user['username']},

Click the link below to reset your password:

{reset_link}

This link expires in 30 minutes.
"""
            msg            = MIMEText(body)
            msg["Subject"] = "Password Reset - NotesApp"
            msg["From"]    = SENDER_EMAIL
            msg["To"]      = email

            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, email, msg.as_string())
            server.quit()

            flash("Password reset link sent to your email!", "success")
            return redirect('/login')

        except Exception as e:
            flash(f"Failed to send email: {str(e)}", "danger")
            return redirect('/forgotpassword')

    return render_template('forgotpassword.html')

# ─── RESET PASSWORD ──────────────────────────────────────────────────────────

@app.route('/resetpassword/<token>', methods=['GET', 'POST'])
def resetpassword(token):
    try:
        email = serializer.loads(token, salt='reset-password', max_age=1800)
    except Exception:
        flash("Invalid or expired link", "danger")
        return redirect('/forgotpassword')

    if request.method == 'POST':
        password         = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match", "danger")
            return redirect(url_for('resetpassword', token=token))

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cur  = conn.cursor()
        cur.execute("UPDATE users SET password=%s WHERE email=%s", (hashed_password, email))
        conn.commit()
        cur.close()
        conn.close()

        flash("Password updated successfully!", "success")
        return redirect('/login')

    return render_template('resetpassword.html')

# ─── CONTACT ─────────────────────────────────────────────────────────────────

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name    = request.form.get('name')
        email   = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')

        body = f"""New message from Contact Form:

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
"""
        try:
            msg            = MIMEText(body)
            msg["Subject"] = subject or "New Contact Form Message"
            msg["From"]    = SENDER_EMAIL
            msg["To"]      = RECEIVER_EMAIL

            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
            server.quit()

            flash("Message sent successfully!", "success")
        except Exception as e:
            flash(f"Error sending message: {str(e)}", "danger")

        return redirect('/contact')

    return render_template('contact.html')

# ─── ABOUT ───────────────────────────────────────────────────────────────────

@app.route('/about')
def about():
    return render_template('about.html')

# ─── RUN ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True)
