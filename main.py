# api/main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import os, uuid, json

app = FastAPI()

DATA_FILE = "database.json"
UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize database if it doesn't exist
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump({"users": {}, "posts": {}, "messages": {}}, f)

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

# --------------------------
# User Signup/Login
# --------------------------
@app.post("/signup")
async def signup(username: str = Form(...), password: str = Form(...)):
    data = load_data()
    if username in data["users"]:
        return {"success": False, "message": "Username exists"}
    data["users"][username] = {"password": password}
    save_data(data)
    return {"success": True}

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    data = load_data()
    user = data["users"].get(username)
    if user and user["password"] == password:
        return {"success": True}
    return {"success": False, "message": "Invalid credentials"}

# --------------------------
# Posts
# --------------------------
@app.post("/create_post")
async def create_post(username: str = Form(...), caption: str = Form(...), file: UploadFile = File(...)):
    filename = f"{uuid.uuid4().hex}_{file.filename}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(await file.read())

    data = load_data()
    post_id = uuid.uuid4().hex
    data["posts"][post_id] = {
        "user": username,
        "caption": caption,
        "image": f"/uploads/{filename}",
