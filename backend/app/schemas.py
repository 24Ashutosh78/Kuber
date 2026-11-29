from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    aliases: str
    unit: str
    current_stock: Decimal
    minimum_stock: Decimal
    purchase_cost: Decimal | None
    active: bool

class VoiceQuantityRequest(BaseModel):
    transcript: str

class VoiceInterpretRequest(BaseModel):
    transcript: str
    action: str = "stock_out"

class CandidateProduct(BaseModel):
    id: int
    name: str
    unit: str


class InterpretedItem(BaseModel):
    product_id: int | None
    product_name: str | None
    quantity: float | None
    unit: str | None
    action: str
    status: str
    source_text: str
    message: str
    candidate_products: list[CandidateProduct] = Field(default_factory=list)

class VoiceInterpretResponse(BaseModel):
    transcript: str
    items: list[InterpretedItem]
    ready_to_confirm: bool
    note: str

class ConfirmItem(BaseModel):
    product_id: int | None = None
    product_name: str | None = None
    quantity: Decimal = Field(gt=0)
    unit: str = Field(min_length=1, max_length=30)
    action: Literal["stock_in", "stock_out", "unmet_demand"]

class ConfirmTransactionRequest(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)
    items: list[ConfirmItem] = Field(min_length=1)

class UndoTransactionRequest(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    aliases: str = Field(default="", max_length=500)
    unit: str = Field(min_length=1, max_length=30)
    initial_stock: Decimal = Field(default=Decimal("0"), ge=0)
    minimum_stock: Decimal = Field(default=Decimal("0"), ge=0)
    purchase_cost: Decimal | None = Field(default=None, ge=0)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    aliases: str | None = Field(default=None, max_length=500)
    unit: str | None = Field(default=None, min_length=1, max_length=30)
    minimum_stock: Decimal | None = Field(default=None, ge=0)
    purchase_cost: Decimal | None = Field(default=None, ge=0)
    active: bool | None = None
    