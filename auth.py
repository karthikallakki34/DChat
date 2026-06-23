from jose import jwt

SECRET_KEY = "secret123"

def hash_password(password):
    return password

def verify_password(password, hashed):
    return password == hashed

def create_token(data):
    return jwt.encode(
        data,
        SECRET_KEY,
        algorithm="HS256"
    )