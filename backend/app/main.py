from contextlib import asynccontextmanager
from collections import defaultdict
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from .database import Base, engine, get_db
from .models import Product, StockTransaction, StockMovement, CustomerDemand
from .schemas import ProductOut, VoiceQuantityRequest, VoiceInterpretRequest, VoiceInterpretResponse, ConfirmTransactionRequest, UndoTransactionRequest
from .seed import seed_products
from .services.quantity_parser import extract_latest_quantity
from .services.voice_interpreter import interpret_transcript
from .services.stock_ledger import confirm_transaction, undo_transaction

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with next(get_db()) as db:
        seed_products(db)
    yield

app = FastAPI(title="Kuber API", description="Voice-first stock and demand management.", version="0.5.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8080", "http://127.0.0.1:8080"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "service": "kuber-api", "database": "connected"}

@app.get("/api/v1/products", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.active.is_(True)).order_by(Product.name).all()

@app.get("/api/v1/dashboard")
def dashboard(db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.active.is_(True)).all()
    low = [p for p in products if p.current_stock <= p.minimum_stock]
    return {"product_count": len(products), "low_stock_count": len(low),
            "low_stock_products": [{"id": p.id, "name": p.name, "current_stock": float(p.current_stock),
            "minimum_stock": float(p.minimum_stock), "unit": p.unit} for p in low],
            "message": "Kuber demo inventory is ready."}

@app.post("/api/v1/voice/quantity")
def voice_quantity(payload: VoiceQuantityRequest):
    result = extract_latest_quantity(payload.transcript)
    if not result["quantity"]:
        note = "Quantity not recognized. Keep this capture pending for verification."
    elif result["corrected"]:
        q = result["quantity"]
        note = f"Correction detected: use {q['normalized_value']} {q['normalized_unit']}. Verify before saving."
    else:
        q = result["quantity"]
        note = f"Quantity detected: {q['normalized_value']} {q['normalized_unit']}. Verify before saving."
    return {"transcript": payload.transcript, **result, "note": note}

@app.post("/api/v1/voice/interpret", response_model=VoiceInterpretResponse)
def voice_interpret(payload: VoiceInterpretRequest, db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.active.is_(True)).all()
    try:
        items, ready = interpret_transcript(payload.transcript, products, payload.action)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not items:
        return {"transcript": payload.transcript, "items": [], "ready_to_confirm": False,
                "note": "No product quantities recognized. Keep this capture pending for verification."}
    return {"transcript": payload.transcript, "items": items, "ready_to_confirm": ready,
            "note": "Interpretation only: inventory has not been changed. Review each item before confirmation."}

@app.post("/api/v1/transactions/confirm")
def confirm_stock_transaction(payload: ConfirmTransactionRequest, db: Session = Depends(get_db)):
    try:
        transaction, duplicate = confirm_transaction(db, payload.idempotency_key, payload.items)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"transaction_id": transaction.id, "status": transaction.status, "duplicate_request": duplicate,
            "message": "Transaction already processed; no duplicate stock change." if duplicate else "Transaction confirmed and ledger entries saved."}

@app.post("/api/v1/transactions/{transaction_id}/undo")
def undo_stock_transaction(transaction_id: int, payload: UndoTransactionRequest, db: Session = Depends(get_db)):
    try:
        transaction, already_undone = undo_transaction(db, transaction_id, payload.idempotency_key)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"reversal_transaction_id": transaction.id, "status": transaction.status, "already_undone": already_undone,
            "message": "Transaction was already undone." if already_undone else "Reversal recorded. Original ledger history was preserved."}

@app.get("/api/v1/transactions/{transaction_id}")
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    transaction = db.query(StockTransaction).filter_by(id=transaction_id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    movements = db.query(StockMovement).filter_by(transaction_id=transaction_id).all()
    demands = db.query(CustomerDemand).filter_by(transaction_id=transaction_id).all()
    return {"transaction_id": transaction.id, "status": transaction.status, "reversal_of_id": transaction.reversal_of_id,
            "created_at": transaction.created_at,
            "stock_movements": [{"product_id": m.product_id, "product_name": m.product.name,
                "movement_type": m.movement_type, "quantity": float(m.quantity), "unit": m.unit} for m in movements],
            "unmet_demand": [{"product_id": d.product_id, "product_name": d.product_name,
                "quantity": float(d.quantity), "unit": d.unit, "reversed": d.reversed} for d in demands]}

@app.get("/api/v1/demand")
def list_customer_demand(db: Session = Depends(get_db)):
    records = db.query(CustomerDemand).filter(CustomerDemand.reversed.is_(False)).all()
    grouped = defaultdict(lambda: {"product_id": None, "product_name": "", "requested_quantity": 0.0, "unit": "", "request_count": 0})
    for record in records:
        key = (record.product_id, record.product_name, record.unit)
        row = grouped[key]
        row["product_id"] = record.product_id
        row["product_name"] = record.product_name
        row["requested_quantity"] += float(record.quantity)
        row["unit"] = record.unit
        row["request_count"] += 1
    products = sorted(grouped.values(), key=lambda x: (-x["request_count"], x["product_name"].lower()))
    return {"total_requests": len(records), "products": products}

@app.get("/api/v1/restock/recommendations")
def restock_recommendations(db: Session = Depends(get_db)):
    products = db.query(Product).filter(Product.active.is_(True)).all()
    demands = db.query(CustomerDemand).filter(CustomerDemand.reversed.is_(False)).all()
    demand_by_product = defaultdict(lambda: {"count": 0, "quantity": 0.0})
    for record in demands:
        if record.product_id is not None:
            demand_by_product[record.product_id]["count"] += 1
            demand_by_product[record.product_id]["quantity"] += float(record.quantity)
    recommendations = []
    for product in products:
        current, minimum = float(product.current_stock), float(product.minimum_stock)
        demand = demand_by_product[product.id]
        low_stock, repeated_demand = current <= minimum, demand["count"] >= 2
        if low_stock or repeated_demand:
            reasons = []
            if low_stock:
                reasons.append("Current stock is at or below the minimum stock threshold.")
            if repeated_demand:
                reasons.append("Customers have requested this product repeatedly.")
            target = minimum * 2 if minimum > 0 else current + demand["quantity"]
            recommendations.append({"product_id": product.id, "product_name": product.name,
                "current_stock": current, "minimum_stock": minimum, "unit": product.unit,
                "unmet_demand_count": demand["count"], "unmet_demand_quantity": round(demand["quantity"], 3),
                "suggested_restock_quantity": round(max(0.0, target - current), 3), "reasons": reasons})
    recommendations.sort(key=lambda x: (-x["unmet_demand_count"], x["current_stock"] - x["minimum_stock"]))
    return {"recommendation_count": len(recommendations), "recommendations": recommendations}
