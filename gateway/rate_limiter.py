import redis

# Connect to Redis
redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

# Rate limit configuration
MAX_REQUESTS = 5        # max requests
WINDOW_SECONDS = 60     # per 60 seconds

def is_request_allowed(user_id: str) -> bool:
    """
    Fixed window rate limiting using Redis
    """
    key = f"rate_limit:{user_id}"

    current_count = redis_client.get(key)

    if current_count is None:
        # First request → set counter with TTL
        redis_client.set(key, 1, ex=WINDOW_SECONDS)
        return True

    if int(current_count) < MAX_REQUESTS:
        redis_client.incr(key)
        return True

    # Limit exceeded
    return False
