from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from typing import List, Optional

# Import DB
from db import db_instance

# Initialize Database
db_instance.connect()

# Create FastAPI App for Frontend
app = FastAPI(title="Finance AML Module")

# Enable CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models for API ---
class AlertStatusUpdate(BaseModel):
    status: str

# --- REST API Endpoints (Frontend) ---

@app.get("/api/alerts")
def get_alerts():
    return db_instance.get_alerts()

@app.get("/api/transactions/{transaction_id}")
def get_transaction(transaction_id: int):
    txn = db_instance.get_transaction_details(transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return txn

@app.put("/api/alerts/{alert_id}/status")
def update_alert(alert_id: int, update: AlertStatusUpdate):
    success = db_instance.update_alert_status(alert_id, update.status)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update")
    return {"message": "Updated successfully"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
