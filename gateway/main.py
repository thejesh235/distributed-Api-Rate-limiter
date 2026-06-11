from fastapi import FastAPI, Request, HTTPException
import httpx
import redis
import time
import uuid
import logging
import jwt

# ---------------- LOGGING SETUP ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger("api-gateway")

# ---------------- JWT SETUP ----------------
SECRET_KEY = "supersecretkey"  # change this
ALGORITHM = "HS256"

# ---------------- APP INIT ----------------
app = FastAPI()

# ---------------- REDIS SETUP ----------------
redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True)

# ---------------- SERVICE MAP ----------------
SERVICE_MAP = {
    "users": "http://127.0.0.1:8001",
    "orders": "http://127.0.0.1:8002"
}

# ---------------- RATE LIMIT ----------------
RATE_LIMIT = 5       # max requests
TIME_WINDOW = 60     # seconds

# ---------------- ROOT ----------------
@app.get("/")
async def root():
    return {"message": "Welcome to API Gateway"}


# ---------------- RATE LIMIT CHECK ----------------
def check_rate_limit(api_key: str):
    key = f"rate:{api_key}"
    count = redis_client.get(key)

    if count is None:
        redis_client.set(key, 1, ex=TIME_WINDOW)
    elif int(count) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    else:
        redis_client.incr(key)


# ---------------- PROXY ROUTE ----------------
@app.api_route("/api/{service}/{path}", methods=["GET", "POST"])
async def proxy(service: str, path: str, request: Request):

    # ---------- REQUEST ID ----------
    request_id = request.headers.get("x-request-id")
    if not request_id:
        request_id = str(uuid.uuid4())

    # ---------- JWT AUTH ----------
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="JWT missing")

    try:
        jwt.decode(token.replace("Bearer ", ""), SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="JWT expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid JWT")

    # ---------- API KEY ----------
    api_key = request.headers.get("x-api-key")
    if not api_key:
        raise HTTPException(status_code=401, detail="API key missing")

    # ---------- RATE LIMIT ----------
    check_rate_limit(api_key)

    # ---------- SERVICE CHECK ----------
    if service not in SERVICE_MAP:
        raise HTTPException(status_code=404, detail="Service not found")

    target_url = f"{SERVICE_MAP[service]}/{path}"

    # ---------- LOG REQUEST ----------
    logger.info(f"[{request_id}] {request.method} /api/{service}/{path} -> {target_url}")

    # ---------- FORWARD REQUEST WITH EXCEPTION HANDLING ----------
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers={**request.headers, "x-request-id": request_id},
                content=await request.body()
            )
        except httpx.ConnectError as e:
            logger.error(f"[{request_id}] Connection error to backend {target_url}: {e}")
            raise HTTPException(status_code=502, detail=f"Backend service unavailable: {e}")
        except Exception as e:
            logger.error(f"[{request_id}] Unexpected gateway error: {e}")
            raise HTTPException(status_code=500, detail=f"Gateway error: {e}")

    # ---------- LOG RESPONSE ----------
    logger.info(f"[{request_id}] Response {response.status_code}")

    # ---------- RETURN BACK JSON ----------
    try:
        return response.json()
    except Exception as e:
        logger.error(f"[{request_id}] Failed to decode JSON from backend: {e}")
        raise HTTPException(status_code=502, detail=f"Invalid JSON from backend: {e}")
