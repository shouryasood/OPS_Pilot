from uuid import uuid4

from fastapi import FastAPI
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="OpsPilot Sample Payment Service")


class PaymentRequest(BaseModel):
    amount: float = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    return {"status": "ready"}


@app.post("/payments")
def create_payment(payment: PaymentRequest):
    return {
        "payment_id": str(uuid4()),
        "status": "accepted",
        "amount": payment.amount,
        "currency": payment.currency,
    }


Instrumentator().instrument(app).expose(
    app, endpoint="/metrics", include_in_schema=False
)
