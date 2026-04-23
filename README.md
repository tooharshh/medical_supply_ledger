# Medical Supply Ledger

This repository is a DBMS project built around a pharmacy and medical supply workflow. It includes a MySQL schema, a large synthetic dataset, a Flask web app for browsing the data, and a Jupyter notebook for analysis.

The project was put together for local use first, so this README is meant to be the one practical guide someone else can follow without jumping between five different files.

## What is in the repo

- MySQL schema and data scripts
- A Flask app with login, dashboard pages, and order views
- Frontend files in `templates/` and `static/`
- A notebook for analysis and basic forecasting
- A Python script that generates mock data

## Project structure

```text
.
|-- 01_create_database.sql
|-- 02_create_tables.sql
|-- 03_insert_sample_data.sql
|-- 04_useful_queries.sql
|-- 05_realistic_data_2023_2026.sql
|-- 09_create_orders_table.sql
|-- 10_alter_orders_add_status.sql
|-- 11_create_users_table.sql
|-- app.py
|-- analysis.ipynb
|-- generate_mock_data.py
|-- requirements.txt
|-- requirements_web.txt
|-- static/
`-- templates/
```

## What you need

- Python 3.10 or newer
- MySQL 8+
- `pip`
- A terminal
- Optional: Jupyter or VS Code if you want to use `analysis.ipynb`

## 1. Create the database

Run the SQL files in this order:

```powershell
mysql -u root -p < 01_create_database.sql
mysql -u root -p medical_supply_ledger < 02_create_tables.sql
mysql -u root -p medical_supply_ledger < 05_realistic_data_2023_2026.sql
mysql -u root -p medical_supply_ledger < 09_create_orders_table.sql
mysql -u root -p medical_supply_ledger < 10_alter_orders_add_status.sql
mysql -u root -p medical_supply_ledger < 11_create_users_table.sql
```

Notes:

- `03_insert_sample_data.sql` is an older sample dataset. Use `05_realistic_data_2023_2026.sql` if you want the larger and more recent data that the app and notebook were built around.
- Importing the large data file can take a little while.

## 2. Create a virtual environment

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.venv\Scripts\Activate.ps1
```

## 3. Install dependencies

For the web app:

```powershell
pip install -r requirements_web.txt
```

For the notebook and analysis work:

```powershell
pip install -r requirements.txt
```

If you want everything in one environment, it is fine to install both.

## 4. Update database settings in the app

Open [app.py](C:/Users/itsha/Desktop/github_repo/dbms project/app.py:1) and update the connection details inside `get_db_connection()`:

```python
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='YOUR_MYSQL_PASSWORD',
        database='medical_supply_ledger'
    )
```

You should also change the Flask secret key before sharing or deploying the app.

## 5. Run the web app

Start it from the project folder:

```powershell
.venv\Scripts\python.exe app.py
```

Then open:

```text
http://127.0.0.1:5000
```

The app redirects unauthenticated users to `/login`.

## 6. Login setup

The app authenticates against the `USERS` table and checks passwords with `bcrypt`. The schema includes a seeded `admin` user, but the repo only stores the hash, not the plain password.

If you want a known login for a fresh setup, create your own admin user after the dependencies are installed:

```powershell
@'
import mysql.connector
import bcrypt

username = "admin_local"
password = "ChangeMeNow123!"
password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD",
    database="medical_supply_ledger"
)
cursor = conn.cursor()
cursor.execute(
    """
    INSERT INTO USERS (username, password_hash, role)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
        password_hash = VALUES(password_hash),
        role = VALUES(role)
    """,
    (username, password_hash, "admin")
)
conn.commit()
cursor.close()
conn.close()
print(f"Created or updated admin user: {username}")
print(f"Password: {password}")
'@ | .\.venv\Scripts\python.exe -
```

After that, log in with the username and password you chose in the script.

## 7. Run the notebook

Open `analysis.ipynb`, make sure the database credentials inside the notebook match your MySQL setup, and run the cells.

The notebook is mainly useful for:

- sales trend analysis
- top medicines and category performance
- customer segmentation
- basic forecasting

## Common issues

### MySQL access denied

Your MySQL username or password in `app.py` is wrong, or MySQL is not running.

### Login page works but credentials fail

The `USERS` table exists, but you do not know the plaintext password for the seeded `admin` row. Create your own admin user with the script above.

### `ModuleNotFoundError: bcrypt`

Install the web requirements again:

```powershell
pip install -r requirements_web.txt
```

### Port 5000 is already in use

Change the last line of `app.py` to use another port, for example:

```python
app.run(debug=True, port=8080)
```

## A few practical notes

- This project is fine for demos, coursework, and local exploration.
- The current app keeps database credentials and the Flask secret key in source code. That is okay for a class project, but not something you would keep for production.
- There are a couple of older SQL and documentation files in the repo history. The current setup path is the one documented here.

## Suggested setup for someone cloning this later

1. Install MySQL and Python.
2. Create the database with the SQL files above.
3. Create a virtual environment.
4. Install `requirements_web.txt`.
5. Update `app.py` with local MySQL credentials.
6. Create a fresh admin user.
7. Run `python app.py`.

That is enough to get the site working on a clean machine.
