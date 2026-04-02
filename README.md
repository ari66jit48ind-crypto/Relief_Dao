# 🌊 ReliefDAO – Transparent Blockchain Disaster Relief

---

## ⚡ EASIEST START — One Command

```bash
pip install django pillow
python run.py
```

`run.py` auto-detects MySQL, falls back to SQLite, runs migrations, loads demo data, and launches the server automatically!

---

## 🐬 MySQL Setup (Recommended for Submission)

### Step 1 — Install MySQL driver
```bash
pip install mysqlclient
```
If that fails on Windows:
```bash
pip install pymysql
```
Then open `reliefdao/__init__.py` and add these 2 lines at the very top:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Step 2 — Create the database
Open MySQL Workbench or your MySQL terminal and run `mysql_setup.sql`, or paste:
```sql
CREATE DATABASE reliefdao CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'reliefdao_user'@'localhost' IDENTIFIED BY 'Relief@2024';
GRANT ALL PRIVILEGES ON reliefdao.* TO 'reliefdao_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 3 — Enable MySQL in settings.py
Open `reliefdao/settings.py` and change:
```python
USE_MYSQL = False   →   USE_MYSQL = True
```

### Step 4 — Migrate and run
```bash
python manage.py makemigrations
python manage.py migrate
python setup_demo.py
python manage.py runserver
```

---

## 💡 MySQL Error Reference

| Error message | Solution |
|---|---|
| `No module named 'MySQLdb'` | `pip install mysqlclient` or use pymysql patch above |
| `Access denied for user 'reliefdao_user'` | Re-run the SQL commands in Step 2 |
| `Can't connect to MySQL server on 'localhost'` | Start MySQL: `net start mysql` (Windows) or `sudo service mysql start` (Linux/Mac) |
| `django.db.utils.OperationalError: (1049) Unknown database` | Run `CREATE DATABASE reliefdao ...` first |
| `mysqlclient fails to install` | Use pymysql + the __init__.py patch shown above |

---

## ⚡ SQLite Quick Setup (No MySQL needed, works instantly)

```bash
pip install django pillow
python manage.py makemigrations
python manage.py migrate
python setup_demo.py
python manage.py runserver
```
Open: **http://127.0.0.1:8000**

---

## 🔐 Demo Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin_relief | Admin@123 |
| Donor | donor_raj | Donor@123 |
| NGO | ngo_priya | NGO@1234 |
| Validator | validator_arjun | Valid@123 |
| DAO Member | dao_member | DAO@12345 |

---

## 🎯 Judge Demo Order

1. Homepage → `http://127.0.0.1:8000` (premium landing page)
2. Login as donor_raj → Donor dashboard
3. Browse a project → Donate to it
4. Login as ngo_priya → Create project / upload proof
5. Login as validator_arjun → Approve/reject proof documents
6. Login as dao_member → Vote on DAO proposals
7. Login as admin_relief → Full admin control panel
8. Django admin → `http://127.0.0.1:8000/admin/`

---

## 🗄️ Database Models (8 SQL Tables)

UserProfile, DisasterProject, Milestone, Donation, ProofDocument, VotingProposal, Vote, Transaction

## 📦 Tech Stack

Backend: Python + Django 4.2 | Database: MySQL / SQLite | Frontend: HTML5 + CSS3 + JS
Auth: Django Auth | Blockchain: Ethereum/Polygon | Storage: IPFS | Governance: Snapshot DAO
