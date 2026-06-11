import httpx

SERVICE_MAP = {
    "users": "http://127.0.0.1:8001",
    "orders": "http://127.0.0.1:8002",
}

async def forward_request(service: str, path: str):
    base_url = SERVICE_MAP.get(service)
    if not base_url:
        return {"error": "Service not found"}

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{base_url}/{path}")
        return response.json()
