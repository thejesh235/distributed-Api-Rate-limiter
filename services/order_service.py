from fastapi import FastAPI

app = FastAPI(title="Order Service")

@app.get("/orders")  # <-- must exactly match this
def get_orders():
    return {
        "service": "order-service",
        "orders": ["order_101", "order_102"]
    }
