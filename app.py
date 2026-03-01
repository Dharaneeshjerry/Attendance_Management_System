"""
FaceAttend - Facial Recognition Attendance System
MySQL Database Version

Requirements:
pip install flask flask-cors opencv-python opencv-contrib-python numpy pandas mysql-connector-python
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import os, json, base64
from datetime import datetime, date
import pandas as pd
import mysql.connector
from mysql.connector import Error

app = Flask(__name__, static_folder='static')
CORS(app)

# ─────────────────────────────────────────────────
#  CHANGE THESE TO YOUR MYSQL DETAILS
# ─────────────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "tiger",  # <-- change this
    "database": "faceattend_db"
}
# ─────────────────────────────────────────────────

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
FACES_DIR   = os.path.join(BASE_DIR, "registered_faces")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
for d in [FACES_DIR, EXPORTS_DIR]: os.makedirs(d, exist_ok=True)

face_cascade  = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
recognizer    = cv2.face.LBPHFaceRecognizer_create()
label_map     = {}
model_trained = False

def get_db():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        print(f"MySQL Error: {e}")
        return None

def query(sql, params=None, fetch=False):
    conn = get_db()
    if not conn: return None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        if fetch:
            result = cursor.fetchall()
            cursor.close(); conn.close()
            return result
        conn.commit()
        lid = cursor.lastrowid
        cursor.close(); conn.close()
        return lid
    except Error as e:
        print(f"Query Error: {e}")
        return None

def init_database():
    conn = get_db()
    if not conn: return False
    cursor = conn.cursor()
    tables = [
        """CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            role ENUM('admin','faculty','student') NOT NULL,
            name VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
        """CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            roll_no VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            department VARCHAR(100),
            year VARCHAR(20),
            face_registered BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
        """CREATE TABLE IF NOT EXISTS subjects (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
        """CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY,
            roll_no VARCHAR(20) NOT NULL,
            subject VARCHAR(100) NOT NULL,
            date DATE NOT NULL,
            status ENUM('Present','Absent') NOT NULL,
            time_in TIME,
            method ENUM('facial_recognition','manual') DEFAULT 'manual',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE KEY unique_att (roll_no, subject, date))"""
    ]
    for t in tables: cursor.execute(t)
    cursor.execute("SELECT COUNT(*) AS c FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""INSERT INTO users (username,password,role,name) VALUES
            ('admin','admin123','admin','Administrator'),
            ('faculty','faculty123','faculty','Dr. Priya Sharma')""")
    cursor.execute("SELECT COUNT(*) AS c FROM subjects")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""INSERT INTO subjects (name) VALUES
            ('Mathematics'),('Physics'),('Chemistry'),('Computer Science'),('English')""")
    conn.commit(); cursor.close(); conn.close()
    print("  Database ready!")
    return True

def decode_image(b64):
    if "," in b64: b64 = b64.split(",")[1]
    arr = np.frombuffer(base64.b64decode(b64), np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)

def train_recognizer():
    global model_trained, label_map
    students = query("SELECT roll_no FROM students WHERE face_registered=TRUE", fetch=True)
    faces, labels = [], []
    label_map = {}
    for idx, s in enumerate(students or []):
        path = os.path.join(FACES_DIR, f"{s['roll_no']}.jpg")
        if not os.path.exists(path): continue
        gray = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2GRAY)
        det  = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(50,50))
        faces.append(cv2.resize(gray if len(det)==0 else gray[det[0][1]:det[0][1]+det[0][3], det[0][0]:det[0][0]+det[0][2]], (200,200)))
        labels.append(idx)
        label_map[idx] = s["roll_no"]
    if faces:
        recognizer.train(faces, np.array(labels))
        model_trained = True
        print(f"  Trained with {len(faces)} face(s).")
    else:
        model_trained = False

@app.route("/api/login", methods=["POST"])
def login():
    d = request.json
    username = d.get("username","").strip()
    password = d.get("password","").strip()
    u = query("SELECT * FROM users WHERE username=%s AND password=%s", (username, password), fetch=True)
    if u:
        user = u[0]
        response = {
            "username": user["username"],
            "name":     user["name"],
            "role":     user["role"]
        }
        # For students, also return their roll_no so dashboard can load their data
        if user["role"] == "student":
            response["roll_no"] = user["username"]  # roll_no IS the username for students
        return jsonify({"success": True, "user": response})
    return jsonify({"success": False, "error": "Invalid credentials"}), 401

@app.route("/api/students", methods=["GET"])
def get_students():
    rows = query("SELECT * FROM students ORDER BY roll_no", fetch=True) or []
    return jsonify({r["roll_no"]: {"name": r["name"], "roll_no": r["roll_no"], "department": r["department"] or "", "year": r["year"] or "", "face_registered": bool(r["face_registered"])} for r in rows})

@app.route("/api/students", methods=["POST"])
def add_student():
    d = request.json
    roll_no  = d.get("roll_no","").strip()
    password = d.get("password","").strip()

    if not roll_no or query("SELECT id FROM students WHERE roll_no=%s", (roll_no,), fetch=True):
        return jsonify({"success": False, "error": "Invalid or duplicate roll number"}), 400
    if not password:
        return jsonify({"success": False, "error": "Password is required for student login"}), 400

    face_reg = False
    fi = d.get("face_image")
    if fi:
        img  = decode_image(fi)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        det  = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(40,40))
        if len(det) == 0:
            return jsonify({"success": False, "error": "No face detected. Use a clear photo."}), 400
        x,y,w,h = det[0]
        cv2.imwrite(os.path.join(FACES_DIR, f"{roll_no}.jpg"), img[y:y+h, x:x+w])
        face_reg = True

    # Insert student record
    query("INSERT INTO students (roll_no,name,department,year,face_registered) VALUES (%s,%s,%s,%s,%s)",
          (roll_no, d.get("name",""), d.get("department",""), d.get("year",""), face_reg))

    # Create login account using roll_no as username
    existing_user = query("SELECT id FROM users WHERE username=%s", (roll_no,), fetch=True)
    if not existing_user:
        query("INSERT INTO users (username,password,role,name) VALUES (%s,%s,'student',%s)",
              (roll_no, password, d.get("name","")))

    train_recognizer()
    return jsonify({"success": True})

@app.route("/api/students/<roll_no>", methods=["DELETE"])
def delete_student(roll_no):
    query("DELETE FROM students WHERE roll_no=%s", (roll_no,))
    path = os.path.join(FACES_DIR, f"{roll_no}.jpg")
    if os.path.exists(path): os.remove(path)
    train_recognizer()
    return jsonify({"success": True})

@app.route("/api/subjects", methods=["GET"])
def get_subjects():
    rows = query("SELECT name FROM subjects ORDER BY name", fetch=True) or []
    return jsonify([r["name"] for r in rows])

@app.route("/api/subjects", methods=["POST"])
def add_subject():
    name = request.json.get("name","").strip()
    if not name or query("SELECT id FROM subjects WHERE name=%s", (name,), fetch=True):
        return jsonify({"success": False, "error": "Invalid or duplicate"}), 400
    query("INSERT INTO subjects (name) VALUES (%s)", (name,))
    return jsonify({"success": True})

@app.route("/api/train", methods=["POST"])
def train_model():
    """Manually trigger model retraining — call after all students registered"""
    students = query("SELECT roll_no FROM students WHERE face_registered=TRUE", fetch=True) or []
    train_recognizer()
    trained_count = len(students)
    if model_trained:
        return jsonify({"success": True, "message": f"Model trained with {trained_count} student(s)!", "count": trained_count})
    return jsonify({"success": False, "message": "No registered faces found. Please register students with face photos first."}), 400

@app.route("/api/recognize", methods=["POST"])
def recognize_face():
    d = request.json
    if not model_trained:
        return jsonify({"success": False, "error": "Register students with face photos first.", "recognized": [], "face_positions": []})
    img  = decode_image(d.get("frame",""))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    det = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50),        # smaller minSize to catch more faces
        flags=cv2.CASCADE_SCALE_IMAGE
    )

    # Always return face positions even if no match (for drawing boxes)
    face_positions = [{"x": int(x), "y": int(y), "w": int(w), "h": int(h)} for (x,y,w,h) in det]

    if len(det) == 0:
        return jsonify({"success": True, "recognized": [], "newly_marked": [], "face_positions": []})

    recognized, newly_marked = [], []
    subject, date_str = d.get("subject",""), d.get("date", str(date.today()))

    for (x,y,w,h) in det:
        try:
            label, conf = recognizer.predict(cv2.resize(gray[y:y+h, x:x+w], (200,200)))
            if conf < 80:
                roll_no  = label_map.get(label,"")
                nm       = query("SELECT name FROM students WHERE roll_no=%s", (roll_no,), fetch=True)
                name_val = nm[0]["name"] if nm else "Unknown"
                recognized.append({"roll_no": roll_no, "name": name_val, "confidence": round((1-conf/100)*100,1)})
            else:
                recognized.append({"roll_no": "", "name": "Unknown", "confidence": 0})
        except:
            recognized.append({"roll_no": "", "name": "Unknown", "confidence": 0})

    if subject:
        for r in recognized:
            if not r["roll_no"]: continue
            exists = query("SELECT id FROM attendance WHERE roll_no=%s AND subject=%s AND date=%s",
                           (r["roll_no"], subject, date_str), fetch=True)
            now_time = datetime.now().strftime("%H:%M:%S")
            if not exists:
                # First time — INSERT
                query("INSERT INTO attendance (roll_no,subject,date,status,time_in,method) VALUES (%s,%s,%s,'Present',%s,'facial_recognition')",
                      (r["roll_no"], subject, date_str, now_time))
                newly_marked.append(r["name"])
            else:
                # Already exists — UPDATE timestamp (as requested)
                query("UPDATE attendance SET time_in=%s WHERE roll_no=%s AND subject=%s AND date=%s",
                      (now_time, r["roll_no"], subject, date_str))
                newly_marked.append(r["name"])

    return jsonify({"success": True, "recognized": recognized, "newly_marked": newly_marked, "face_positions": face_positions})

@app.route("/api/attendance/mark", methods=["POST"])
def mark_manual():
    d = request.json
    subject, date_str = d.get("subject"), d.get("date", str(date.today()))
    for roll_no, status in d.get("records",{}).items():
        exists = query("SELECT id FROM attendance WHERE roll_no=%s AND subject=%s AND date=%s", (roll_no,subject,date_str), fetch=True)
        if exists:
            query("UPDATE attendance SET status=%s,method='manual' WHERE roll_no=%s AND subject=%s AND date=%s", (status,roll_no,subject,date_str))
        else:
            query("INSERT INTO attendance (roll_no,subject,date,status,time_in,method) VALUES (%s,%s,%s,%s,%s,'manual')",
                  (roll_no, subject, date_str, status, datetime.now().strftime("%H:%M:%S")))
    return jsonify({"success": True})

@app.route("/api/attendance", methods=["GET"])
def get_attendance():
    rows = query("SELECT a.roll_no,a.subject,a.date,a.status,a.time_in,a.method FROM attendance a ORDER BY a.date DESC", fetch=True) or []
    result = {}
    for r in rows:
        key = f"{r['subject']}_{r['date']}"
        if key not in result:
            result[key] = {"subject": r["subject"], "date": str(r["date"]), "records": {}}
        result[key]["records"][r["roll_no"]] = {"status": r["status"], "time": str(r["time_in"]) if r["time_in"] else "", "method": r["method"]}
    return jsonify(result)

@app.route("/api/stats", methods=["GET"])
def get_stats():
    ts = query("SELECT COUNT(*) AS c FROM students", fetch=True)[0]["c"]
    tsub = query("SELECT COUNT(*) AS c FROM subjects", fetch=True)[0]["c"]
    tsess = query("SELECT COUNT(DISTINCT CONCAT(subject,'_',date)) AS c FROM attendance", fetch=True)[0]["c"]
    total = query("SELECT COUNT(*) AS c FROM attendance", fetch=True)[0]["c"]
    pres  = query("SELECT COUNT(*) AS c FROM attendance WHERE status='Present'", fetch=True)[0]["c"]
    return jsonify({"total_students": ts, "total_subjects": tsub, "total_sessions": tsess,
                    "total_records": total, "present_count": pres,
                    "avg_attendance": round(pres/total*100,1) if total else 0})

@app.route("/api/export/csv", methods=["GET"])
def export_csv():
    rows = query("SELECT a.roll_no,s.name,s.department,a.subject,a.date,a.status,a.time_in,a.method FROM attendance a LEFT JOIN students s ON a.roll_no=s.roll_no ORDER BY a.date DESC", fetch=True)
    if not rows: return jsonify({"success": False}), 400
    df = pd.DataFrame([{"Roll No":r["roll_no"],"Name":r["name"] or "","Department":r["department"] or "","Subject":r["subject"],"Date":str(r["date"]),"Status":r["status"],"Time":str(r["time_in"]) if r["time_in"] else "","Method":r["method"]} for r in rows])
    fn = f"attendance_{date.today()}.csv"
    df.to_csv(os.path.join(EXPORTS_DIR, fn), index=False)
    return send_from_directory(EXPORTS_DIR, fn, as_attachment=True)

@app.route("/api/chat", methods=["POST"])
def chat():
    msg = request.json.get("message","").lower().strip()
    if any(w in msg for w in ["hello","hi","hey"]): return jsonify({"reply":"Hello! Ask me about attendance, students, or stats!"})
    if "today" in msg:
        rows = query("SELECT subject,SUM(status='Present') AS p,COUNT(*) AS t FROM attendance WHERE date=%s GROUP BY subject", (str(date.today()),), fetch=True)
        if not rows: return jsonify({"reply":"No sessions today yet."})
        return jsonify({"reply":"Today:\n"+"\n".join(f"• {r['subject']}: {r['p']}/{r['t']}" for r in rows)})
    if any(w in msg for w in ["stats","overall","total","summary"]):
        total = query("SELECT COUNT(*) AS c FROM attendance",fetch=True)[0]["c"]
        pres  = query("SELECT COUNT(*) AS c FROM attendance WHERE status='Present'",fetch=True)[0]["c"]
        st    = query("SELECT COUNT(*) AS c FROM students",fetch=True)[0]["c"]
        pct   = round(pres/total*100,1) if total else 0
        return jsonify({"reply":f"Stats:\n• Students: {st}\n• Avg Attendance: {pct}%\n• Total Records: {total}"})
    if "absent" in msg:
        rows = query("SELECT DISTINCT s.name FROM attendance a JOIN students s ON a.roll_no=s.roll_no WHERE a.status='Absent'",fetch=True)
        return jsonify({"reply":"Absent:\n"+"\n".join(f"• {r['name']}" for r in rows) if rows else "No absences!"})
    if any(w in msg for w in ["low","75","defaulter"]):
        rows = query("SELECT s.name,SUM(a.status='Present') AS p,COUNT(*) AS t FROM attendance a JOIN students s ON a.roll_no=s.roll_no GROUP BY a.roll_no HAVING p/t<0.75",fetch=True)
        return jsonify({"reply":"Below 75%:\n"+"\n".join(f"• {r['name']}: {round(r['p']/r['t']*100,1)}%" for r in rows) if rows else "All above 75%!"})
    return jsonify({"reply":"Ask: today's attendance, overall stats, absent students, low attendance warnings!"})

@app.route("/")
def index(): return send_from_directory("static", "index.html")

if __name__ == "__main__":
    print("="*50)
    print("  FaceAttend - MySQL Version")
    print("="*50)
    if init_database():
        train_recognizer()
        print("  Open: http://localhost:5000")
        print("="*50)
        app.run(debug=True, host="0.0.0.0", port=5000)
    else:
        print("  Could not connect to MySQL!")
        print("  Check DB_CONFIG in app.py")
        input("  Press Enter to exit...")
