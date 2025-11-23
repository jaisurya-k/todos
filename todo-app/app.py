from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import psycopg2
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')


# Database configuration for Render
def get_db_connection():
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL:
        # For Render
        conn = psycopg2.connect(DATABASE_URL, sslmode='require')
    else:
        # For local development
        conn = psycopg2.connect(
            dbname=os.environ.get('DB_NAME', 'todo_db'),
            user=os.environ.get('DB_USER', 'postgres'),
            password=os.environ.get('DB_PASSWORD', '@jk3'),
            host=os.environ.get('DB_HOST', 'localhost'),
            port=os.environ.get('DB_PORT', '5432')
        )
    return conn


# Routes
@app.route('/')
def index():
    conn = get_db_connection()
    todos = []
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, task, completed, created_at FROM todos ORDER BY created_at DESC")
        todos_data = cur.fetchall()

        for todo in todos_data:
            todos.append({
                'id': todo[0],
                'task': todo[1],
                'completed': todo[2],
                'created_at': todo[3].strftime('%Y-%m-%d %H:%M') if todo[3] else ''
            })

        cur.close()
    except Exception as e:
        logger.error(f"Error fetching todos: {e}")
        flash("Error loading todos", "danger")
    finally:
        if conn:
            conn.close()

    return render_template('index.html', todos=todos)


@app.route('/add', methods=['POST'])
def add_todo():
    task = request.form.get('task', '').strip()

    if not task:
        flash("Task cannot be empty!", "warning")
        return redirect(url_for('index'))

    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO todos (task, completed, created_at) VALUES (%s, %s, %s)",
            (task, False, datetime.now())
        )
        conn.commit()
        cur.close()
        flash("Task added successfully!", "success")
    except Exception as e:
        logger.error(f"Error adding todo: {e}")
        flash("Error adding task", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for('index'))


@app.route('/complete/<int:todo_id>')
def complete_todo(todo_id):
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE todos SET completed = TRUE WHERE id = %s", (todo_id,))
        conn.commit()
        cur.close()
        flash("Task completed!", "success")
    except Exception as e:
        logger.error(f"Error completing todo: {e}")
        flash("Error completing task", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for('index'))


@app.route('/delete/<int:todo_id>')
def delete_todo(todo_id):
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM todos WHERE id = %s", (todo_id,))
        conn.commit()
        cur.close()
        flash("Task deleted!", "success")
    except Exception as e:
        logger.error(f"Error deleting todo: {e}")
        flash("Error deleting task", "danger")
    finally:
        if conn:
            conn.close()

    return redirect(url_for('index'))


@app.route('/api/todos', methods=['GET'])
def api_todos():
    conn = get_db_connection()
    todos = []
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, task, completed, created_at FROM todos ORDER BY created_at DESC")
        todos_data = cur.fetchall()

        for todo in todos_data:
            todos.append({
                'id': todo[0],
                'task': todo[1],
                'completed': todo[2],
                'created_at': todo[3].strftime('%Y-%m-%d %H:%M') if todo[3] else ''
            })

        cur.close()
    except Exception as e:
        logger.error(f"Error fetching todos: {e}")
    finally:
        if conn:
            conn.close()

    return jsonify(todos)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)