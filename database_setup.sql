-- ================================================
--  FaceAttend - MySQL Database Setup
--  Run this in MySQL Workbench or Command Line
-- ================================================

-- Step 1: Create the database
CREATE DATABASE IF NOT EXISTS faceattend_db;

-- Step 2: Use it
USE faceattend_db;

-- Step 3: Tables are created automatically by app.py
--         But you can also create them manually here:

CREATE TABLE IF NOT EXISTS users (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    username   VARCHAR(50) UNIQUE NOT NULL,
    password   VARCHAR(100) NOT NULL,
    role       ENUM('admin','faculty','student') NOT NULL,
    name       VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS students (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    roll_no         VARCHAR(20) UNIQUE NOT NULL,
    name            VARCHAR(100) NOT NULL,
    department      VARCHAR(100),
    year            VARCHAR(20),
    face_registered BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS subjects (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    name       VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS attendance (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    roll_no    VARCHAR(20) NOT NULL,
    subject    VARCHAR(100) NOT NULL,
    date       DATE NOT NULL,
    status     ENUM('Present','Absent') NOT NULL,
    time_in    TIME,
    method     ENUM('facial_recognition','manual') DEFAULT 'manual',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_att (roll_no, subject, date)
);

-- Step 4: Insert default login users
INSERT IGNORE INTO users (username, password, role, name) VALUES
('admin',   'admin123',   'admin',   'Administrator'),
('faculty', 'faculty123', 'faculty', 'Dr. Priya Sharma');

-- Step 5: Insert default subjects
INSERT IGNORE INTO subjects (name) VALUES
('Mathematics'), ('Physics'), ('Chemistry'),
('Computer Science'), ('English');

-- ================================================
-- To VIEW your data anytime, run these:
-- ================================================
-- SELECT * FROM students;
-- SELECT * FROM attendance;
-- SELECT * FROM subjects;
-- SELECT * FROM users;
-- ================================================

SELECT 'Database setup complete!' AS Status;
