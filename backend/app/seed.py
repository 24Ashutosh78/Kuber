from sqlalchemy.orm import Session
from .models import Product

# English, Hinglish and Devanagari aliases are stored together.
# Keep aliases comma-separated because the voice interpreter splits on
# commas, semicolons and pipes.
DEMO_PRODUCTS = [
    {
        "name": "Sugar",
        "aliases": "chini,cheeni,sugar,चीनी,शक्कर",
        "unit": "kg",
        "current_stock": 18,
        "minimum_stock": 10,
        "purchase_cost": 38,
    },
    {
        "name": "Rin Soap",
        "aliases": "rin sabun,rin soap,रिन साबुन,रिन",
        "unit": "unit",
        "current_stock": 24,
        "minimum_stock": 8,
        "purchase_cost": 10,
    },
    {
        "name": "Bikaneri Bhujia",
        "aliases": "bikaneri,bikaneri bhujia,बीकानेरी भुजिया",
        "unit": "packet",
        "current_stock": 6,
        "minimum_stock": 10,
        "purchase_cost": 22,
    },
    {
        "name": "Haldiram Bhujia",
        "aliases": "haldiram,haldiram bhujia,हल्दीराम भुजिया",
        "unit": "packet",
        "current_stock": 12,
        "minimum_stock": 8,
        "purchase_cost": 25,
    },
    {
        "name": "Rice",
        "aliases": "chawal,rice,चावल",
        "unit": "kg",
        "current_stock": 32,
        "minimum_stock": 12,
        "purchase_cost": 42,
    },
    {
        "name": "Dal",
        "aliases": "dal,lentils,दाल",
        "unit": "kg",
        "current_stock": 9,
        "minimum_stock": 10,
        "purchase_cost": 85,
    },
]


def seed_products(db: Session):
    """Create demo products, or refresh aliases without resetting live stock."""
    for item in DEMO_PRODUCTS:
        product = db.query(Product).filter(Product.name == item["name"]).first()

        if product is None:
            db.add(Product(**item))
            continue

        # Existing databases already have demo products. Update only aliases;
        # never reset current_stock, minimum_stock or purchase_cost here.
        product.aliases = item["aliases"]

    db.commit()
