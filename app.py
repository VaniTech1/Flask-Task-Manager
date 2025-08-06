from flask import Flask, render_template, request, redirect, session, flash
from flask_mysqldb import MySQL
from datetime import datetime


app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Needed for session

# Configure MySQL
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''   # Leave blank if no password
app.config['MYSQL_DB'] = 'flasklogin'

mysql = MySQL(app)


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()

        if user:
            flash("Email already registered!", "danger")
            return redirect('/register')

        cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        mysql.connection.commit()
        cur.close()

        flash("Registration Successful!", "success")
        return redirect('/')

    return render_template('register.html')


@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
    user = cur.fetchone()
    cur.close()

    if user:
        session['loggedin'] = True
        session['username'] = user[1]
        session['user_email'] = user[2]
        return redirect('/dashboard')
    else:
        session.clear()  # ✅ Clear any leftover session data
        flash("Invalid email or password", "danger")
        return redirect('/')


@app.route('/login', methods=['GET'])
def login_page():
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'loggedin' in session:
        return render_template('dashboard.html', username=session['username'])
    else:
        flash("Please login to access the dashboard", "warning")
        return redirect('/')


@app.route('/profile')
def profile():
    if 'loggedin' in session and 'user_email' in session:
        cur = mysql.connection.cursor()
        cur.execute("SELECT name, email FROM users WHERE email = %s", (session['user_email'],))
        user = cur.fetchone()
        cur.close()
        return render_template('profile.html', name=user[0], email=user[1])
    else:
        return redirect('/')


@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if 'loggedin' in session and 'user_email' in session:
        if request.method == 'POST':
            new_name = request.form['name']
            new_email = request.form['email']

            cur = mysql.connection.cursor()
            cur.execute("UPDATE users SET name = %s, email = %s WHERE email = %s", (new_name, new_email, session['user_email']))
            mysql.connection.commit()
            cur.close()

            session['username'] = new_name
            session['user_email'] = new_email

            flash("Profile updated successfully!", "success")
            return redirect('/profile')

        else:
            cur = mysql.connection.cursor()
            cur.execute("SELECT name, email FROM users WHERE email = %s", (session['user_email'],))
            user = cur.fetchone()
            cur.close()
            return render_template('edit_profile.html', name=user[0], email=user[1])
    else:
        return redirect('/')


@app.route('/change-password', methods=['GET', 'POST'])
def change_password():
    if 'loggedin' in session and 'user_email' in session:
        if request.method == 'POST':
            old_password = request.form['old_password']
            new_password = request.form['new_password']
            confirm_password = request.form['confirm_password']

            cur = mysql.connection.cursor()
            cur.execute("SELECT password FROM users WHERE email = %s", (session['user_email'],))
            current_password = cur.fetchone()[0]

            if old_password != current_password:
                flash("Old password is incorrect.", "danger")
                return redirect('/change-password')

            if new_password != confirm_password:
                flash("New passwords do not match.", "danger")
                return redirect('/change-password')

            cur.execute("UPDATE users SET password = %s WHERE email = %s", (new_password, session['user_email']))
            mysql.connection.commit()
            cur.close()

            flash("Password updated successfully!", "success")
            return redirect('/profile')
        else:
            return render_template('change_password.html')
    else:
        return redirect('/')


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    if 'loggedin' in session and 'user_email' in session:
        cur = mysql.connection.cursor()

        # Add new task (POST)
        if request.method == 'POST' and 'title' in request.form:
            title = request.form['title']
            description = request.form['description']
            due_date = request.form['due_date']
            category = request.form['category']
            cur.execute("INSERT INTO tasks (user_email, title, description, due_date, category) VALUES (%s, %s, %s, %s, %s)",
                (session['user_email'], title, description, due_date, category))
            mysql.connection.commit()


        # Check for search keyword
        keyword = request.args.get('search')
        if keyword:
            query = """SELECT * FROM tasks WHERE user_email = %s AND 
                       (title LIKE %s OR description LIKE %s)"""
            values = (session['user_email'], f"%{keyword}%", f"%{keyword}%")
            cur.execute(query, values)
        else:
            cur.execute("SELECT * FROM tasks WHERE user_email = %s", (session['user_email'],))

        user_tasks = cur.fetchall()
        # Task stats
        cur.execute("SELECT COUNT(*) FROM tasks WHERE user_email = %s", (session['user_email'],))
        total_tasks = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM tasks WHERE user_email = %s AND status = 'pending'", (session['user_email'],))
        pending_tasks = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM tasks WHERE user_email = %s AND status = 'done'", (session['user_email'],))
        done_tasks = cur.fetchone()[0]

        cur.close()

        today = datetime.today().date()
        return render_template('tasks.html',
                       tasks=user_tasks,
                       username=session['username'],
                       keyword=keyword,
                       today=today,
                       total_tasks=total_tasks,
                       pending_tasks=pending_tasks,
                       done_tasks=done_tasks)


    else:
        flash("Please login to manage tasks.", "warning")
        return redirect('/')


@app.route('/complete-task/<int:task_id>')
def complete_task(task_id):
    if 'loggedin' in session:
        cur = mysql.connection.cursor()
        cur.execute("UPDATE tasks SET status = 'done' WHERE id = %s AND user_email = %s", (task_id, session['user_email']))
        mysql.connection.commit()
        cur.close()
        flash("Task marked as completed!", "success")
    return redirect('/tasks')


@app.route('/delete-task/<int:task_id>')
def delete_task(task_id):
    if 'loggedin' in session:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM tasks WHERE id = %s AND user_email = %s", (task_id, session['user_email']))
        mysql.connection.commit()
        cur.close()
        flash("Task deleted.", "info")
    return redirect('/tasks')


if __name__ == '__main__':
    app.run(debug=True)
