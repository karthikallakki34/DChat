from fastapi import FastAPI, WebSocket, Depends
from sqlalchemy.orm import Session

from database import *
from models import *
from auth import *

app = FastAPI()

Base.metadata.create_all(bind=engine)

connections = {}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "DChat Backend Running"}

@app.post("/signup")
def signup(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    user = User(
        username=username,
        password=hash_password(password)
    )

    db.add(user)
    db.commit()

    return {"message": "User Created"}

@app.post("/login")
def login(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user:
        return {"error": "User Not Found"}

    if not verify_password(
        password,
        user.password
    ):
        return {"error": "Wrong Password"}

    token = create_token(
        {"user_id": user.id}
    )

    return {"token": token}

@app.get("/users")
def users(db: Session = Depends(get_db)):
    return db.query(User).all()

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    user_id: int
):
    await websocket.accept()

    connections[user_id] = websocket

    while True:
        data = await websocket.receive_text()

        for uid, conn in connections.items():
            if uid != user_id:
                await conn.send_text(data)