from fastapi import FastAPI

app = FastAPI(title="User Service")

@app.get("/users")  # <-- must exactly match this
def get_users():
    return {
        "service": "user-service",
        "users": ["Alice", "Bob", "Charlie"]
    }
