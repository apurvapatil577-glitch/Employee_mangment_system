from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import sqlite3
import os
import uuid

app = FastAPI()

# ================= PATH SETUP =================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

print(BASE_DIR)
print(os.path.join(BASE_DIR, "templates"))
print(os.path.exists(os.path.join(BASE_DIR, "templates", "register.html")))

templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# ================= DATABASE =================
def init_db():
    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    # Employees Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        first_name TEXT,
        email TEXT,
        country TEXT,
        state TEXT,
        city TEXT,
        photo TEXT,
        resume TEXT,
        video TEXT
    )
    """)

    # Admin Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    # Default Admin
    cursor.execute(
        "SELECT * FROM admin WHERE username=?",
        ("admin",)
    )

    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO admin(username, password) VALUES(?, ?)",
            ("admin", "admin123")
        )

    conn.commit()
    conn.close()


init_db()

@app.get("/login")
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )

@app.post("/login")
def login(
    username: str = Form(...),
    password: str = Form(...)
):

    if username == "admin" and password == "admin123":
        return RedirectResponse(
            url="/dashboard",
            status_code=303
        )

    return {"error": "Invalid Username or Password"}

@app.get("/dashboard")
def dashboard(request: Request):

    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "total_employees": total_employees
        }
    )

@app.get("/register-page")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )

@app.get("/logout")
def logout():

    return RedirectResponse(
        url="/login",
        status_code=303
    )

@app.get("/")
def home():
    return RedirectResponse(
        url="/login",
        status_code=303
    )

# ================= REGISTER =================
@app.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    first_name: str = Form(...), 
    email: str = Form(...),
    country: str = Form(...),
    state: str = Form(...),
    city: str = Form(...),
    photo: UploadFile = File(...),
    resume: UploadFile = File(...),
    video: UploadFile = File(...)
):
    
    if username.strip() == "":
     return {"error": "Username Required"}
    

    uid = str(uuid.uuid4())

    photo_name = f"{uid}_{photo.filename}"
    resume_name = f"{uid}_{resume.filename}"
    video_name = f"{uid}_{video.filename}"

    with open(os.path.join(UPLOAD_DIR, photo_name), "wb") as f:
        f.write(await photo.read())

    with open(os.path.join(UPLOAD_DIR, resume_name), "wb") as f:
        f.write(await resume.read())

    with open(os.path.join(UPLOAD_DIR, video_name), "wb") as f:
        f.write(await video.read())

    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO employees
    (username, first_name, email, country, state, city, photo, resume, video)
    VALUES (?,    ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        username,
        first_name,
        email,
        country,
        state,
        city,
        photo_name,
        resume_name,
        video_name
    ))

    conn.commit()
    conn.close()

    return RedirectResponse(
    url="/employees",
    status_code=303
)

# ================= EMPLOYEE LIST =================
@app.get("/employees")
def employees(request: Request):

    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="employees.html",
        context={
            "employees": data,
            "total_employees": total_employees
        }
    )

@app.get("/view/{id}")
def view_employee(request: Request, id: int):

    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees WHERE id=?", (id,))
    employee = cursor.fetchone()

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="view.html",
        context={"employee": employee}
    )

@app.get("/edit/{id}")
def edit_employee(request: Request, id: int):

    conn = sqlite3.connect("employee.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM employees WHERE id=?", (id,))
    employee = cursor.fetchone()

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="edit.html",
        context={"employee": employee}
    )

@app.post("/update/{id}")
def update_employee(
    id: int,
    username: str = Form(...),
    first_name: str = Form(...),
    email: str = Form(...),
    country: str = Form(...),
    state: str = Form(...),
    city: str = Form(...)
):

    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE employees
    SET username=?,
        first_name=?,
        email=?,
        country=?,
        state=?,
        city=?
    WHERE id=?
    """,
    (
        username,
        first_name,
        email,
        country,
        state,
        city,
        id
    ))

    conn.commit()
    conn.close()

    return RedirectResponse(
        url="/employees",
        status_code=303
    )

@app.get("/delete/{id}")
def delete_employee(id: int):

    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM employees WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return RedirectResponse(
        url="/employees",
        status_code=303
    )