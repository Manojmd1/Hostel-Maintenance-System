from flask import Flask, request, jsonify, render_template, session
import csv, os
from datetime import datetime

# --- Flask App ---
app = Flask(__name__, instance_relative_config=True)
app.secret_key = "supersecretkey"  # required for login sessions

# Ensure instance folder exists
os.makedirs(app.instance_path, exist_ok=True)

# File paths
COMPLAINT_FILE = os.path.join(app.instance_path, "hostel_maintenance.csv")
USER_FILE = os.path.join(app.instance_path, "users.csv")

# --- CSV Utilities ---
def init_files():
    # Complaints file
    if not os.path.exists(COMPLAINT_FILE):
        with open(COMPLAINT_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "Student Name", "Room Number", "Contact", "Issue Type",
                "Initial Complaint Date", "Delay Duration", "Description", "Status"
            ])
    # Users file
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Name", "Room", "Contact", "Email", "Password"])

def add_user(row):
    with open(USER_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(row)

def get_all_users():
    if not os.path.exists(USER_FILE):
        return []
    with open(USER_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)

def add_complaint_to_file(row):
    with open(COMPLAINT_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(row)

def get_all_complaints():
    if not os.path.exists(COMPLAINT_FILE):
        return []
    with open(COMPLAINT_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)

def overwrite_all_complaints(rows):
    fieldnames = [
        "Student Name", "Room Number", "Contact", "Issue Type",
        "Initial Complaint Date", "Delay Duration", "Description", "Status"
    ]
    with open(COMPLAINT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fieldnames})

# Initialize CSVs
init_files()

# --- Routes ---
@app.route('/')
def index():
    return render_template("index.html")

# ✅ Register
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get("name", "").strip()
    room = data.get("room", "").strip()
    contact = data.get("contact", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    users = get_all_users()
    for u in users:
        if u["Email"] == email:
            return jsonify({"success": False, "message": "Email already exists!"})

    add_user([name, room, contact, email, password])
    return jsonify({"success": True, "message": "Registration successful!"})

# ✅ Login
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    users = get_all_users()
    for u in users:
        if u["Email"] == email and u["Password"] == password:
            session["user"] = u["Name"]
            return jsonify({"success": True, "message": "Login successful!"})
    return jsonify({"success": False, "message": "Invalid credentials!"})

# ✅ Logout
@app.route('/logout')
def logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out!"})

# ✅ Complaints (only for logged in users)
@app.route('/api/list')
def api_list():
    if "user" not in session:
        return jsonify({"success": False, "message": "Please login first"})
    return jsonify(get_all_complaints())

# ✅ Add Complaint
@app.route('/api/add', methods=['POST'])
def api_add():
    if "user" not in session:
        return jsonify({"success": False, "message": "Please login first"})
    try:
        data = request.get_json() or {}
        name = (data.get('name') or '').strip()
        room = (data.get('room') or '').strip()
        contact = (data.get('contact') or '').strip()
        issue = (data.get('issue') or '').strip()
        description = (data.get('description') or '').strip()

        complaint_date = datetime.now().strftime('%d-%m-%Y')
        delay = ""  # you can calculate later if needed

        add_complaint_to_file([
            name, room, contact, issue, complaint_date, delay, description, 'Pending'
        ])
        return jsonify({'success': True, 'message': 'Complaint submitted successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# ✅ Update Complaint
@app.route('/api/update', methods=['POST'])
def api_update():
    try:
        data = request.get_json() or {}
        index = int(data.get('index'))
        status = (data.get('status') or 'Pending').strip()

        rows = get_all_complaints()
        if index < 0 or index >= len(rows):
            return jsonify({'success': False, 'error': 'Index out of range'})

        rows[index]['Status'] = status
        overwrite_all_complaints(rows)

        return jsonify({'success': True, 'updated': rows[index]})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)