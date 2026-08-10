import os
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.dependencies import get_db, get_current_admin
from app.models.product import Product
from app.models.product_image import ProductImage
from app.models.category import Category
from app.models.user import User
from app.schemas import ProductCreate, ProductUpdate, ProductOut, ProductImageOut
from app.utils import save_product_image

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=list[ProductOut])
def list_products(
    db: Session = Depends(get_db),
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 20,
):
    query = db.query(Product).filter(Product.is_active == True)  # noqa: E712

    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    if category_id:
        query = query.filter(Product.categories.any(Category.id == category_id))

    return query.offset(skip).limit(limit).all()


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", response_model=ProductOut, status_code=201)
def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    data = product_in.model_dump(exclude={"category_ids"})
    product = Product(**data)

    if product_in.category_ids:
        product.categories = (
            db.query(Category).filter(Category.id.in_(product_in.category_ids)).all()
        )

    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    data = product_in.model_dump(exclude_unset=True, exclude={"category_ids"})
    for field, value in data.items():
        setattr(product, field, value)

    if product_in.category_ids is not None:
        product.categories = (
            db.query(Category).filter(Category.id.in_(product_in.category_ids)).all()
        )

    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()


@router.post("/{product_id}/images", response_model=ProductImageOut, status_code=201)
def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    try:
        image_url = save_product_image(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # First image uploaded for a product becomes the primary one.
    is_primary = len(product.images) == 0
    image = ProductImage(product_id=product.id, image_url=image_url, is_primary=is_primary)
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


@router.delete("/{product_id}/images/{image_id}", status_code=204)
def delete_product_image(
    product_id: int,
    image_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    image = (
        db.query(ProductImage)
        .filter(ProductImage.id == image_id, ProductImage.product_id == product_id)
        .first()
    )
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

   
    filepath = image.image_url.lstrip("/")
    if os.path.exists(filepath):
        os.remove(filepath)

    db.delete(image)
    db.commit()