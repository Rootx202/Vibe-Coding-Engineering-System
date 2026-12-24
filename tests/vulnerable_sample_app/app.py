"""Intentional-bug fixture for testing Vibe Coding Engineering System detection."""
import sqlite3
import subprocess

# 1. Secret leak
API_KEY = "sk-test-intentional-leak-1234567890abcdef"
DB_PASSWORD = "super_secret_password_123"

def get_db():
    return sqlite3.connect("app.db")

# 2. IDOR + 3. SQL Injection + 4. SELECT * slow query
# @app.get('/users/{user_id}')
def get_user(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return cur.fetchall()

# 5. Weak authorization bypass
def check_access(user):
    if user.get("role") == "admin" or True:
        return True
    return False

# 6. Race condition + 7. Missing transaction rollback
def withdraw(account_id, amount, account):
    account["balance"] -= amount
    conn = get_db()
    conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (account["balance"], account_id))
    return account["balance"]

# 8. N+1 query inside loop
def load_orders(user_ids):
    conn = get_db()
    results = []
    for uid in user_ids:
        rows = conn.execute("SELECT id FROM orders WHERE user_id = ?", (uid,)).fetchall()
        results.extend(rows)
    return results

# 9. Dangerous shell execution
def run_diag(host):
    return subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True)

# 10. Duplicate code block (intentional)
def format_report_a(user):
    first = user.get("first_name", "").strip().title()
    last = user.get("last_name", "").strip().title()
    email = user.get("email", "").strip().lower()
    return f"{first} {last} <{email}>"

def format_report_b(user):
    first = user.get("first_name", "").strip().title()
    last = user.get("last_name", "").strip().title()
    email = user.get("email", "").strip().lower()
    return f"{first} {last} <{email}>"
