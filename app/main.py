from datetime import datetime
from fastapi import Request
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from . import crud, email_sync, models, ocr, pdfgen, price_api
from .config import settings
from .database import SessionLocal, engine
from .schemas import (
    EmailResponse,
    InvoiceCreate,
    InvoiceResponse,
    OcrPreviewResponse,
    ProductCreate,
    ProductResponse,
    SyncResult,
    TokenResponse,
    UserCreate,
)

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="OCR Dashboard", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/register", response_model=TokenResponse, tags=["Auth"])
def register(
     request: Request,
     payload: UserCreate,
     db: Session = Depends(get_db)
):
    fingerprint = request.headers.get("X-Brower-Fingerprint", "unknown")
    print(f"[REGISTER] New user: {payload.email} | Device: {payload.email} | Device: {fingerprint}")

    if crud.get_user_by_email(db, paylod.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    user = crud.create_user(db, payoad.email, payload.password)
    access_token = crud.create_access_token(user.id)
    return TokenResponse(access_token=access_token)

@app.post("/token", response_model=TokenResponse, tags=["Auth"])
def login(
      form_data: OAuth2PasswordRequestForm = Depends(),
      db: Session = Depends(get_db)
):


fingerprint = request.headers.get("X-Broser-Fingerrprint", "unknow")
print(f"[LOGIN] User: {from_data.username} | Device: {fingerprint}")



user = crud.authenticate_user(db, from_data.username, from_data.password)
if not user:
    raise HTTPExceptioon(status_code=400, detail=Incorrect email or password)
access_token = crud.create_access_token(user.id)
return TokenResponse(access_token=access_token)

@app.post("/register", response_model=TokenResponse, tags=["Auth"])
def register(
    request: Request,
    payload: UserCreate,
    db: Session = Depends(get_db)
):
    
    device_info = request.headers.get("X-Device-Info", "")
    print(f"[REGISTER] New user: {payload.email} | Device: {device_info}")
    user = crud.create_user(db, payload.email, payload.password, device_info=device_info)

      




@app.post("/register", response_model=TokenResponse, tags=["Auth"])
def register(
    request: Request,
    payload: UserCreate, 
    db: Session = Depends(get_db)
):
    device_info = request.headers.get("X-Device-Info", "")
    # ...


@app.post("/token", response_model=TokenResponse, tags=["Auth"])
def login(
    request: Request,
    from_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    gpu_info = request.headers.get("X-GPU-Info", "{}")
    user = crud.authenticate_user(db, from_data.username, from_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    user.gpu_info = gpu_info
    db.commit()
    db.refresh(user)




oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    user_id = crud.verify_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    user = crud.get_user(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    return user


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/register", response_model=TokenResponse, tags=["Auth"])
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    user = crud.create_user(db, payload.email, payload.password)
    access_token = crud.create_access_token(user.id)
    return TokenResponse(access_token=access_token)


@app.post("/token", response_model=TokenResponse, tags=["Auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    access_token = crud.create_access_token(user.id)
    return TokenResponse(access_token=access_token)


@app.post("/ocr/preview", response_model=OcrPreviewResponse, tags=["OCR"])
async def preview_ocr(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_user),
):
    contents = await file.read()
    if not contents:
        raise HTTPException(status_code=400, detail="Empty file")

    image_path = ocr.save_temp_image(contents, file.filename or "upload.jpg")
    try:
        result = ocr.process_image(image_path)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return OcrPreviewResponse(
        raw_text=result["raw_text"],
        serial_number=result["serial_number"],
        name=result["name"],
        check_code=result["check_code"],
        temp_image_path=image_path,
    )


@app.post("/products", response_model=ProductResponse, tags=["Products"])
def create_product(
    payload: ProductCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = crud.create_product(
        db,
        user_id=current_user.id,
        serial_number=payload.serial_number,
        name=payload.name,
        check_code=payload.check_code,
        asin=payload.asin,
    )
    return product


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products(
    limit: int = 50,
    offset: int = 0,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return crud.list_products(db, current_user.id, limit=limit, offset=offset)


@app.post("/invoices", response_model=InvoiceResponse, tags=["Invoices"])
def create_invoice(
    payload: InvoiceCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = crud.get_product(db, payload.product_id, current_user.id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    invoice = crud.create_invoice(
        db,
        user_id=current_user.id,
        product_id=payload.product_id,
        purchase_date=payload.purchase_date,
        price=payload.price,
        currency=payload.currency,
        notes=payload.notes,
    )

    html = pdfgen.render_invoice_html(invoice)
    pdf_bytes = pdfgen.html_to_pdf(html)
    pdf_path = pdfgen.save_invoice_pdf(invoice.id, pdf_bytes)
    invoice = crud.update_invoice_pdf_path(db, invoice, pdf_path)
    return invoice


@app.get("/invoices", response_model=list[InvoiceResponse], tags=["Invoices"])
def list_invoices(
    limit: int = 50,
    offset: int = 0,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return crud.list_invoices(db, current_user.id, limit=limit, offset=offset)


@app.get("/invoices/{invoice_id}/pdf", tags=["Invoices"])
def get_invoice_pdf(
    invoice_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    invoice = crud.get_invoice(db, invoice_id, current_user.id)
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    html = pdfgen.render_invoice_html(invoice)
    pdf_bytes = pdfgen.html_to_pdf(html)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="invoice_{invoice_id}.pdf"'},
    )


@app.get("/prices/history", tags=["Prices"])
def price_history(
    q: str,
    asin: str | None = None,
    start: str | None = None,
    end: str | None = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    start_dt = datetime.fromisoformat(start) if start else None
    end_dt = datetime.fromisoformat(end) if end else None
    try:
        return price_api.get_or_fetch_history(
            db,
            user_id=current_user.id,
            product_name=q,
            asin=asin,
            start=start_dt,
            end=end_dt,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/emails", response_model=list[EmailResponse], tags=["Emails"])
def list_emails(
    limit: int = 20,
    offset: int = 0,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return crud.get_emails(db, current_user.id, limit=limit, offset=offset)


@app.post("/emails/sync", response_model=SyncResult, tags=["Emails"])
def sync_emails(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        synced, skipped = email_sync.sync_emails(db, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return SyncResult(synced=synced, skipped=skipped)


@app.post("/emails/{uid}/mark", tags=["Emails"])
def mark_email(
    uid: str,
    processed: bool,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    email = crud.set_email_processed(db, current_user.id, uid, processed)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return {"uid": uid, "processed": processed}
