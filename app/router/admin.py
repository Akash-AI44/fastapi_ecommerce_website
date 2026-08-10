from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.dependencies import get_db, get_current_admin
from app.models.user import User
from app.models.product import Product
from app.models.order import Order
from app.schemas import OrderOut

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    return {
        "total_users": db.query(func.count(User.id)).scalar(),
        "total_products": db.query(func.count(Product.id)).scalar(),
        "total_orders": db.query(func.count(Order.id)).scalar(),
        "total_revenue": db.query(func.coalesce(func.sum(Order.total_amount), 0))
        .filter(Order.status != "cancelled")
        .scalar(),
    }


@router.get("/orders", response_model=list[OrderOut])
def list_all_orders(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    
    return db.query(Order).order_by(Order.created_at.desc()).all()