from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import engine, Base, get_db

import models
import schema

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-Commerce APIs",
    version="1.0.0",
)


@app.post(
    "/customers/",
    response_model=schema.CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Customers"],
)
async def create_customer(
    customer: schema.CustomerCreate, db: Session = Depends(get_db)
):
    """
    Registers a new customer profile. Restricts processing if email vector collision occurs.
    """

    existing_customer = (
        db.query(models.Customer)
        .filter(models.Customer.email == customer.email)
        .first()
    )
    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A customer profile with this email address already exists.",
        )

    db_customer = models.Customer(
        full_name=customer.full_name,
        email=customer.email,
        phone_number=customer.phone_number,
    )

    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


@app.post(
    "/products/",
    response_model=schema.ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
async def create_product(product: schema.ProductCreate, db: Session = Depends(get_db)):
    """
    Adds a new item to the product master catalog. Rejects duplicate SKUs.
    """

    existing_product = (
        db.query(models.Product).filter(models.Product.sku == product.sku).first()
    )
    if existing_product:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product SKU conflict. This Stock Keeping Unit already exists in catalog records.",
        )

    db_product = models.Product(**product.model_dump())

    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@app.post(
    "/orders/",
    response_model=schema.OrderResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Orders"],
)
async def place_order(order_data: schema.OrderCreate, db: Session = Depends(get_db)):
    """
    Executes core checkout processing logic: Verifies entities, checks inventory thresholds,
    deducts stock, isolates purchase pricing snapshots, and persists transactional records atomically.
    """

    customer = (
        db.query(models.Customer)
        .filter(models.Customer.id == order_data.customer_id)
        .first()
    )
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Referenced customer configuration identity does not exist.",
        )

    items_added_total = 0
    order_items_to_create = []

    for item in order_data.items:
        product = (
            db.query(models.Product)
            .filter(models.Product.id == item.product_id)
            .first()
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product record ID {item.product_id} was not found in active inventory catalogs.",
            )

        if product.quantity_in_stock < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Inventory deficit for item '{product.name}'. Requested: {item.quantity}, Current Available Stock: {product.quantity_in_stock}.",
            )

        product.quantity_in_stock -= item.quantity
        line_item_price = product.price * item.quantity
        items_added_total += line_item_price

        order_item_link = models.OrderItem(
            product_id=product.id,
            quantity=item.quantity,
            price_at_purchase=product.price,
        )
        order_items_to_create.append(order_item_link)

    db_order = models.Order(
        customer_id=order_data.customer_id,
        total_amount=items_added_total,
        items=order_items_to_create,
    )

    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order
