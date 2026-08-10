from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_user, get_current_admin
from app.models.user import User
from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas import OrderCreate, OrderOut, OrderStatusUpdate

router = APIRouter(prefix="/orders", tags=["Orders"])

VALID_STATUSES = {"pending", "paid", "shipped", "delivered", "cancelled"}


@router.post("", response_model=OrderOut, status_code=201)
def create_order(
    order_in: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    cart = current_user.cart
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order = Order(user_id=current_user.id, total_amount=0, shipping_address=order_in.shipping_address)
    db.add(order)
    db.flush()  # assigns order.id without committing yet

    total = 0.0
    for cart_item in cart.items:
        product = cart_item.product
        if product.stock < cart_item.quantity:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Not enough stock for '{product.name}'")

        db.add(OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=cart_item.quantity,
            price_at_purchase=product.price,
        ))
        product.stock -= cart_item.quantity
        total += product.price * cart_item.quantity

    order.total_amount = total

    for item in list(cart.items):
        db.delete(item)

    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
def list_my_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order or (order.user_id != current_user.id and not current_user.is_admin):
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.put("/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    status_in: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if status_in.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail=f"Status must be one of {sorted(VALID_STATUSES)}")

    order.status = status_in.status
    db.commit()
    db.refresh(order)
    return order