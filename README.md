# 📝 Flask Task Manager App

A full-stack Task Manager web application built using **Python (Flask)** and **MySQL**, featuring:

- 🔐 User Registration & Login
- 🧾 Profile Management & Password Change
- ✅ Task Creation, Completion, and Deletion
- 🏷️ Task Categories (Work, Study, Personal, etc.)
- ⏰ Due Date Tracking with Overdue Highlighting
- 🔍 Search Functionality
- 📊 Summary Stats (Total, Pending, Done)
- 🌙 Dark Mode Toggle with Local Storage

---

## 🚀 Features

| Feature                | Description                                                  |
|------------------------|--------------------------------------------------------------|
| 👤 User System          | Register, login, logout, edit profile, change password       |
| 🧠 Task Management      | Add, delete, and complete tasks                              |
| 🏷️ Categories           | Assign tasks to tags like Work, Study, Personal, etc.        |
| 📅 Due Dates            | Add deadlines and auto-highlight overdue tasks (⚠️ red)       |
| 🔍 Search Bar           | Filter tasks by title or description                         |
| 📊 Dashboard Stats      | View total, pending, and completed task count                |
| 🌗 Dark Mode            | Toggle between light and dark themes (persists on refresh)   |

---
## 💻 Tech Stack

- **Backend**: Python, Flask, MySQL (via `flask-mysqldb`)
- **Frontend**: HTML, Bootstrap 5, CSS
- **Database**: MySQL / phpMyAdmin
- **Auth**: Session-based authentication with Flash messaging

  
## Set up MySQL database:

**Create a database (e.g., flasklogin)
Import users and tasks tables using SQL:**

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE tasks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_email VARCHAR(100),
    title VARCHAR(255),
    description TEXT,
    status VARCHAR(10) DEFAULT 'pending',
    due_date DATE,
    category VARCHAR(50)
);

## Run the app:
python app.py

**Visit http://127.0.0.1:5000 in your browser.**

