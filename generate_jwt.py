import jwt
import time

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

payload = {
    "user": "user12",
    "exp": int(time.time()) + 600
}

token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
print("Your JWT token:")
print(token)
