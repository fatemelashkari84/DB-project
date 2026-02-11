# 🎨 Art Gallery Management System

### A Flask-based web application for managing an art gallery system, including customers and sales operations.


---

## 🚀 Features

- Add and manage customers
- Prevent duplicate client IDs
- Authentication pages (Login / Register)
- Database integration (PostgreSQL)
- Form validation and error handling

---

## 🛠 Tech Stack

- Python 3
- Flask
- HTML5 / CSS3
- Jinja2
- PostgreSQL

---

## 📂 Project Structure

```
project/
│
├── app.py
├── templates/
│ ├── base.html
│ ├── add_customer.html
│ ├── customers.html
│ ├── login.html
│ └── register.html
|       .
        .
        .
│
├── static/
│ ├── css/
│ └──style/
│
├── .gitignore
└── README.md
```
## ⚙️ Installation & Setup

### 1. Clone the repository

### 2. Create virtual environment
```
python -m venv venv
```
#### Activate it:

### Windows:

```
venv\Scripts\activate
```
#### Mac/Linux:

``` 
source venv/bin/activate
```

### 3. Install dependencies
```
pip install flask psycopg2
```

## 🗄 Database Setup
### Create database:

```
CREATE DATABASE gallery_db;
```
### Users Table
```
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);
```
### Customers Table
```
CREATE TABLE client (
    client_ID INT PRIMARY KEY,
    name VARCHAR,
    lastname VARCHAR,
    email VARCHAR,
    phone VARCHAR,
    address VARCHAR,
    postal_code VARCHAR,
    history_of_purchases VARCHAR,
    customer_level VARCHAR
);
```
### Staff Table
```
CREATE TABLE gallery_staff(
   name VARCHAR,
   lastname VARCHAR,
   phone VARCHAR,
   staff_ID INT PRIMARY KEY,
   position VARCHAR,
   hire_date DATE,
   birth_date DATE,
   national_ID VARCHAR
);
```
### Artworks Table
```
CREATE TABLE artworks(
   title VARCHAR,
   artwork_ID BIGINT PRIMARY KEY,
   artistID INT,
   level VARCHAR,
   price BIGINT,
   creation_date DATE,
   size VARCHAR,
   status VARCHAR,
   place_of_creation VARCHAR,
   art_style VARCHAR,
   client_ID INT,
   sold_at TIMESTAMP
);

```
## ▶️ Run Application
```
python app.py
```
### Open browser:
```
http://127.0.0.1:5000
```
### Application starts from login page.

## 🔐 Authentication
- Passwords stored as password_hash

- Session key used: user_id

- Protected route example:
```
if not session.get("user_id"):
    return redirect(url_for("login"))
```
## 🛡 Duplicate ID Handling
### Database errors (like duplicate primary key) are handled using try/except
### Users receive flash message instead of crash.

## 📌 Notes
- Do NOT upload database credentials

- Use parameterized queries

- Always hash passwords

- Add .env to .gitignore if needed