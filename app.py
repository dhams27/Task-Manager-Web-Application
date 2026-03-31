from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secretkey"


def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


# ---------- REGISTER ----------
@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        conn.execute('INSERT INTO users (username, password) VALUES (?, ?)',
                     (username, password))
        conn.commit()
        conn.close()
        return redirect('/login')

    return render_template('register.html')


# ---------- LOGIN ----------
@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username=? AND password=?',
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            return redirect('/')

    return render_template('login.html')


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- DASHBOARD ----------
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect('/login')

    conn = get_db_connection()

    tasks = conn.execute(
        'SELECT * FROM tasks WHERE user_id=?',
        (session['user_id'],)
    ).fetchall()

    total = conn.execute(
        'SELECT COUNT(*) FROM tasks WHERE user_id=?',
        (session['user_id'],)
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Completed' AND user_id=?",
        (session['user_id'],)
    ).fetchone()[0]

    pending = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE status='Pending' AND user_id=?",
        (session['user_id'],)
    ).fetchone()[0]

    conn.close()

    return render_template('index.html',
                           tasks=tasks,
                           total=total,
                           completed=completed,
                           pending=pending)


# ---------- ADD TASK ----------
@app.route('/add', methods=('GET', 'POST'))
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        due_date = request.form['due_date']
        status = request.form['status']

        conn = get_db_connection()
        conn.execute('''
            INSERT INTO tasks (title, description, due_date, status, user_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, description, due_date, status, session['user_id']))
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_task.html')


# ---------- EDIT ----------
@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit_task(id):
    conn = get_db_connection()
    task = conn.execute('SELECT * FROM tasks WHERE id=?', (id,)).fetchone()

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        due_date = request.form['due_date']
        status = request.form['status']

        conn.execute('''
            UPDATE tasks
            SET title=?, description=?, due_date=?, status=?
            WHERE id=?
        ''', (title, description, due_date, status, id))

        conn.commit()
        conn.close()

        return redirect('/')

    conn.close()
    return render_template('edit_task.html', task=task)


# ---------- DELETE ----------
@app.route('/delete/<int:id>')
def delete_task(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM tasks WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')


# ---------- SEARCH ----------
@app.route('/search', methods=('POST',))
def search():
    keyword = request.form['keyword']
    conn = get_db_connection()

    tasks = conn.execute(
        "SELECT * FROM tasks WHERE title LIKE ?",
        ('%' + keyword + '%',)
    ).fetchall()

    conn.close()

    return render_template('index.html', tasks=tasks,
                           total=0, completed=0, pending=0)


# ---------- DATABASE ----------
if __name__ == '__main__':
    conn = sqlite3.connect('database.db')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            due_date TEXT,
            status TEXT,
            user_id INTEGER
        )
    ''')

    conn.close()
    app.run(debug=True)