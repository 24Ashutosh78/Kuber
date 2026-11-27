from sqlalchemy.orm import Session
from .models import Product

DEMO_PRODUCTS = [
    {"name": "Sugar", "aliases": "chini,cheeni,sugar", "unit": "kg", "current_stock": 18, "minimum_stock": 10, "purchase_cost": 38},
    {"name": "Rin Soap", "aliases": "rin sabun,rin soap", "unit": "unit", "current_stock": 24, "minimum_stock": 8, "purchase_cost": 10},
    {"name": "Bikaneri Bhujia", "aliases": "bikaneri,bikaneri bhujia", "unit": "packet", "current_stock": 6, "minimum_stock": 10, "purchase_cost": 22},
    {"name": "Haldiram Bhujia", "aliases": "haldiram,haldiram bhujia", "unit": "packet", "current_stock": 12, "minimum_stock": 8, "purchase_cost": 25},
    {"name": "Rice", "aliases": "chawal,rice", "unit": "kg", "current_stock": 32, "minimum_stock": 12, "purchase_cost": 42},
    {"name": "Dal", "aliases": "dal,lentils", "unit": "kg", "current_stock": 9, "minimum_stock": 10, "purchase_cost": 85},
]

def seed_products(db: Session):
    if db.query(Product).count() > 0:
        return
    for item in DEMO_PRODUCTS:
        db.add(Product(**item))
    db.commit()
