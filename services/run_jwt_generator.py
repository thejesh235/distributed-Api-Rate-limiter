import jwt
import time

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

payload = {
    "user": "user12",
    "exp": int(time.time()) + 600  # 10 minutes
}

token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# IMPORTANT: ensure string format
if isinstance(token, bytes):
    token = token.decode("utf-8")

print(token)