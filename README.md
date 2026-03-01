# 👁️ FaceAttend — AI Attendance Management System

Automated attendance tracking using **facial recognition**, built with Python (Flask) + HTML/CSS/JS.

---

## 📁 Project Structure

```
FaceAttend/
├── app.py                  # Flask backend (main server)
├── requirements.txt        # Python dependencies
├── run.sh                  # Setup & launch script
├── static/
│   └── index.html          # Frontend (all-in-one HTML)
├── registered_faces/       # Student face images (auto-created)
├── attendance_data/        # JSON data files (auto-created)
│   ├── students.json
│   ├── attendance.json
│   ├── subjects.json
│   └── users.json
└── exports/                # CSV exports (auto-created)
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.8 or higher
- pip3
- A webcam

### Step 1: Install system dependencies (Ubuntu/Debian)
```bash
sudo apt-get install cmake build-essential libopenblas-dev liblapack-dev
```

### Step 2: Install Python packages
```bash
pip3 install flask flask-cors opencv-python face-recognition numpy pandas
```

> **Note:** `face-recognition` requires `dlib` which needs cmake. If it fails:
> ```bash
> pip3 install cmake
> pip3 install dlib
> pip3 install face-recognition
> ```

### Step 3: Run
```bash
python3 app.py
```
Then open **http://localhost:5000** in your browser.

---

## 🔑 Default Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Faculty | `faculty` | `faculty123` |

---

## ✨ Features

### 👁️ Facial Recognition Attendance
- Live webcam feed with real-time face detection
- Automatically marks students as Present when face is recognized
- Confidence score display
- Session-based tracking (subject + date)

### 📊 Dashboard
- Live stats: total students, subjects, sessions, avg attendance
- Recent session history
- Quick action shortcuts

### 📋 Reports
- Filter by subject and/or student
- View method (AI facial recognition vs Manual)
- Export to CSV

### 📈 Summary
- Student-wise attendance percentages
- Visual progress bars
- Color-coded alerts (green ≥75%, amber ≥50%, red <50%)

### 👤 Student Management
- Register students with face photo
- Upload face image or capture from webcam
- View all registered students

### 💬 AI Chat Assistant
- Natural language queries
- Ask about today's attendance, absentees, low-attendance students
- Subject-wise statistics

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/login` | Authenticate user |
| GET | `/api/students` | List all students |
| POST | `/api/students` | Register student + face |
| DELETE | `/api/students/<roll>` | Remove student |
| GET | `/api/subjects` | List subjects |
| POST | `/api/subjects` | Add subject |
| POST | `/api/recognize` | Recognize face & mark attendance |
| POST | `/api/attendance/mark` | Manual attendance marking |
| GET | `/api/attendance` | Get all attendance records |
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/export/csv` | Export attendance as CSV |
| POST | `/api/chat` | Chat assistant query |

---

## 📝 How to Use

### Marking Attendance via Facial Recognition
1. Log in as **admin** or **faculty**
2. Go to **Facial Recognition** page
3. Select subject and date
4. Click **Start Camera**
5. Click **⚡ Scan Face**
6. Recognized students are automatically marked **Present**

### Registering a Student
1. Go to **Students** → **Register Student**
2. Fill in name, roll number, department, year
3. Upload or capture a face photo
4. Click **Register Student**

### Exporting Reports
1. Go to **Reports**
2. Optionally filter by subject/student
3. Click **⬇ Export CSV**

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask, Flask-CORS |
| Face Recognition | `face-recognition` library (dlib) |
| Computer Vision | OpenCV |
| Data Storage | JSON files |
| Export | Pandas |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Fonts | Outfit + JetBrains Mono (Google Fonts) |

---

## 🎓 For College Submission

This project demonstrates:
- **AI/ML** — Face detection and recognition using HOG + SVM (dlib)
- **Computer Vision** — Real-time webcam processing with OpenCV
- **Web Development** — REST API (Flask) + Single-page frontend
- **Database** — JSON-based persistent storage
- **Data Analysis** — Attendance statistics and CSV export
