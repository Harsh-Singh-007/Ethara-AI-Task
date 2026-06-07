from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from decimal import Decimal


class Product(BaseModel):
    name: str = Field(..., max_length=255)
    sku: str = Field(..., max_length=50)
    price: Decimal = Field(..., gt=0)
    quantity_in_stock: int = Field(default=0, ge=0)


class ProductCreate(Product):
    pass


class ProductResponse(Product):
    id: int

    class Config:
        from_attributes = True


class Customer(BaseModel):
    full_name: str = Field(..., max_length=100)
    email: EmailStr
    phone_number: str = Field(..., max_length=20)


class CustomerCreate(Customer):
    pass


class CustomerResponse(Customer):
    id: int

    class Config:
        from_attributes = True


class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    customer_id: int
    items: list[OrderItem] = Field(..., min_items=1)


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    price_at_purchase: Decimal

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    customer_id: int
    total_amount: Decimal
    created_at: datetime
    items: list[OrderItemResponse]

    class Config:
        from_attributes = True
