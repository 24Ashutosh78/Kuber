from sqlalchemy import (
    Column, Integer, String, Numeric, Boolean, DateTime, ForeignKey,
    UniqueConstraint, func
)
from sqlalchemy.orm import relationship
from .database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, unique=True, index=True)
    aliases = Column(String(500), nullable=False, default="")
    unit = Column(String(30), nullable=False, default="unit")
    current_stock = Column(Numeric(12, 3), nullable=False, default=0)
    minimum_stock = Column(Numeric(12, 3), nullable=False, default=0)
    purchase_cost = Column(Numeric(12, 2), nullable=True)
    active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class StockTransaction(Base):
    __tablename__ = "stock_transactions"

    id = Column(Integer, primary_key=True, index=True)
    idempotency_key = Column(String(100), nullable=False, unique=True, index=True)
    status = Column(String(20), nullable=False, default="confirmed")
    reversal_of_id = Column(Integer, ForeignKey("stock_transactions.id"), nullable=True, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class StockMovement(Base):
    __tablename__ = "stock_movements"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("stock_transactions.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    movement_type = Column(String(20), nullable=False)  # stock_in or stock_out
    quantity = Column(Numeric(12, 3), nullable=False)
    unit = Column(String(30), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product")

class CustomerDemand(Base):
    __tablename__ = "customer_demand"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("stock_transactions.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True, index=True)
    product_name = Column(String(120), nullable=False)
    quantity = Column(Numeric(12, 3), nullable=False)
    unit = Column(String(30), nullable=False)
    reversed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
