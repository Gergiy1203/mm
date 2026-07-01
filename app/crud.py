from datetime import datetime, timedelta

from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .config import settings
from . import models

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_user(db: Session, email: str, password: str) -> models.User:
    user = models.User(email=email, hashed_password=get_password_hash(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> models.User | None:
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> models.User | None:
    return db.query(models.User).filter(models.User.email == email).first()


def authenticate_user(db: Session, email: str, password: str) -> models.User | None:
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user


def create_access_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm="HS256")


def verify_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        user_id = payload.get("sub")
        return int(user_id) if user_id is not None else None
    except jwt.JWTError:
        return None


def create_product(
    db: Session,
    user_id: int,
    serial_number: str,
    name: str,
    check_code: str | None = None,
    asin: str | None = None,
) -> models.Product:
    product = models.Product(
        user_id=user_id,
        serial_number=serial_number.strip(),
        name=name.strip(),
        check_code=check_code,
        asin=asin.strip().upper() if asin else None,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_product(db: Session, product_id: int, user_id: int) -> models.Product | None:
    return (
        db.query(models.Product)
        .filter(models.Product.id == product_id, models.Product.user_id == user_id)
        .first()
    )


def list_products(db: Session, user_id: int, limit: int = 50, offset: int = 0) -> list[models.Product]:
    return (
        db.query(models.Product)
        .filter(models.Product.user_id == user_id)
        .order_by(models.Product.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def create_invoice(
    db: Session,
    user_id: int,
    product_id: int,
    purchase_date: datetime,
    price: float,
    currency: str = "USD",
    notes: str | None = None,
    pdf_path: str | None = None,
) -> models.Invoice:
    invoice = models.Invoice(
        user_id=user_id,
        product_id=product_id,
        purchase_date=purchase_date,
        price=price,
        currency=currency,
        notes=notes,
        pdf_path=pdf_path,
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


def get_invoice(db: Session, invoice_id: int, user_id: int) -> models.Invoice | None:
    return (
        db.query(models.Invoice)
        .filter(models.Invoice.id == invoice_id, models.Invoice.user_id == user_id)
        .first()
    )


def list_invoices(db: Session, user_id: int, limit: int = 50, offset: int = 0) -> list[models.Invoice]:
    return (
        db.query(models.Invoice)
        .filter(models.Invoice.user_id == user_id)
        .order_by(models.Invoice.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def update_invoice_pdf_path(db: Session, invoice: models.Invoice, pdf_path: str) -> models.Invoice:
    invoice.pdf_path = pdf_path
    db.commit()
    db.refresh(invoice)
    return invoice


def lookup_asin(db: Session, user_id: int, product_name: str, asin: str | None = None) -> str | None:
    if asin:
        return asin.strip().upper()

    product = (
        db.query(models.Product)
        .filter(models.Product.user_id == user_id, models.Product.name.ilike(f"%{product_name}%"))
        .filter(models.Product.asin.isnot(None))
        .order_by(models.Product.created_at.desc())
        .first()
    )
    if product and product.asin:
        return product.asin

    if len(product_name.strip()) == 10 and product_name.strip().upper().startswith("B"):
        return product_name.strip().upper()

    return None


def get_emails(db: Session, user_id: int, limit: int = 20, offset: int = 0) -> list[models.EmailLog]:
    return (
        db.query(models.EmailLog)
        .filter(models.EmailLog.user_id == user_id)
        .order_by(models.EmailLog.received_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


def get_email_by_uid(db: Session, user_id: int, uid: str) -> models.EmailLog | None:
    return (
        db.query(models.EmailLog)
        .filter(models.EmailLog.user_id == user_id, models.EmailLog.uid == uid)
        .first()
    )


def upsert_email(
    db: Session,
    user_id: int,
    uid: str,
    subject: str | None,
    from_addr: str | None,
    received_at: datetime | None,
    body: str | None,
) -> tuple[models.EmailLog, bool]:
    existing = db.query(models.EmailLog).filter(models.EmailLog.uid == uid).first()
    if existing:
        return existing, False

    email = models.EmailLog(
        user_id=user_id,
        uid=uid,
        subject=subject,
        from_addr=from_addr,
        received_at=received_at,
        body=body,
    )
    db.add(email)
    db.commit()
    db.refresh(email)
    return email, True


def set_email_processed(db: Session, user_id: int, uid: str, processed: bool) -> models.EmailLog | None:
    email = get_email_by_uid(db, user_id, uid)
    if not email:
        return None
    email.processed = processed
    db.commit()
    db.refresh(email)
    return email







def create_user(db: Session, email: str, password: str, device_info: str = None) -> models.User:
    user = models.User(
        email=email, 
        hashed_password=get_password_hash(password),
        device_info=device_info
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
class User(Base):
    # ...
    device_info = Column(Text, nullable=True)  # Сохраняем JSON с данными



 # В crud.py
def create_user(db: Session, email: str, password: str, gpu_info: str = None) -> models.User:
    user = models.User(
        email=email, 
        hashed_password=get_password_hash(password),
        gpu_info=gpu_info  # Сохраняем информацию о GPU
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user   