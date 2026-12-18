import os, secrets, hashlib, hmac
from datetime import datetime, date
from decimal import Decimal
from pathlib import Path
from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Date, ForeignKey, Text, func
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, Session

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'gestionpro.db'}")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Company(Base):
    __tablename__ = 'companies'
    id = Column(Integer, primary_key=True)
    name = Column(String(160), nullable=False)
    currency = Column(String(8), default='FCFA')
    created_at = Column(DateTime, default=datetime.utcnow)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False)
    full_name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, nullable=False, index=True)
    password_hash = Column(String(300), nullable=False)
    role = Column(String(20), default='admin')
    company = relationship('Company')

class Product(Base):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    sku = Column(String(60), default='')
    quantity = Column(Integer, default=0)
    unit_price = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Customer(Base):
    __tablename__ = 'customers'
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    name = Column(String(160), nullable=False)
    phone = Column(String(50), default='')
    email = Column(String(180), default='')

class Sale(Base):
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    product = relationship('Product')
    customer = relationship('Customer')

class Expense(Base):
    __tablename__ = 'expenses'
    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey('companies.id'), nullable=False, index=True)
    label = Column(String(180), nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String(80), default='Autre')
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)
app = FastAPI(title='GESTIONPRO', version='0.1.0')
app.add_middleware(SessionMiddleware, secret_key=os.getenv('SESSION_SECRET', 'dev-only-change-before-deploy'), https_only=os.getenv('COOKIE_SECURE', 'false').lower() == 'true', same_site='lax')
app.mount('/static', StaticFiles(directory=BASE_DIR / 'static'), name='static')
templates = Jinja2Templates(directory=BASE_DIR / 'templates')



def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 240000)
    return salt.hex() + '$' + digest.hex()


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split('$', 1)

        digest = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            bytes.fromhex(salt_hex),
            240000
        )

        return hmac.compare_digest(digest.hex(), digest_hex)

    except Exception:
        return False



def ensure_superadmin():
    email = os.getenv("SUPERADMIN_EMAIL", "").strip().lower()
    password = os.getenv("SUPERADMIN_PASSWORD", "")

    if not email or not password:
        print("GESTIONPRO ADMIN: VARIABLES MANQUANTES")
        print("EMAIL PRESENT:", bool(email))
        print("PASSWORD PRESENT:", bool(password))
        return

    db = SessionLocal()

    try:
        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing:
            existing.role = "superadmin"
            db.commit()
            print("GESTIONPRO ADMIN: ROLE SUPERADMIN MIS A JOUR")
            return

        company = Company(
            name="GESTIONPRO Administration",
            currency="FCFA"
        )

        db.add(company)
        db.flush()

        admin = User(
            company_id=company.id,
            full_name="Super Administrateur",
            email=email,
            password_hash=hash_password(password),
            role="superadmin"
        )

        db.add(admin)
        db.commit()
        print("GESTIONPRO ADMIN: COMPTE CREE")

    except Exception as e:
        db.rollback()
        print("GESTIONPRO ADMIN ERROR:", str(e))
        raise

    finally:
        db.close()


    try:
        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing:
            existing.role = "superadmin"
            db.commit()
            print("GESTIONPRO ADMIN: ROLE SUPERADMIN MIS A JOUR")
            return

        company = Company(
            name="GESTIONPRO Administration",
            currency="FCFA"
        )

        db.add(company)
        db.flush()

        admin = User(
            company_id=company.id,
            full_name="Super Administrateur",
            email=email,
            password_hash=hash_password(password),
            role="superadmin"
        )

        db.add(admin)
        db.commit()
        print("GESTIONPRO ADMIN: COMPTE CREE")

    except Exception as e:
        db.rollback()
        print("GESTIONPRO ADMIN ERROR:", str(e))
        raise

    finally:
        db.close()



def check_superadmin():
    db = SessionLocal()
    try:
        email = os.getenv("SUPERADMIN_EMAIL", "").strip().lower()
        user = db.query(User).filter(User.email == email).first()

        if user:
            print("GESTIONPRO ADMIN FOUND:", user.email, user.role)
        else:
            print("GESTIONPRO ADMIN NOT FOUND")
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()


def require_user(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail='Connexion requise')
    return user


def require_superadmin(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user or user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    return user


def page(request: Request, name: str, user=None, **context):
    return templates.TemplateResponse(name, {'request': request, 'user': user, **context})

        print("GESTIONPRO ADMIN: ROLE SUPERADMIN MIS A JOUR")
        return

        company = Company(
            name="GESTIONPRO Administration",
            currency="FCFA"
        )

        db.add(company)
        db.flush()

        admin = User(
            company_id=company.id,
            full_name="Super Administrateur",
            email=email,
            password_hash=hash_password(password),
          role="superadmin"
        )

        db.add(admin)
        db.commit()
        print("GESTIONPRO ADMIN: COMPTE CREE")

    except Exception as e:
        db.rollback()
        print("GESTIONPRO ADMIN ERROR:", str(e))
        raise

    finally:
        db.close()


def check_superadmin():
    db = SessionLocal()
    try:
        email = os.getenv("SUPERADMIN_EMAIL", "").strip().lower()
        user = db.query(User).filter(User.email == email).first()

        if user:
            print("GESTIONPRO ADMIN FOUND:", user.email, user.role)
        else:
            print("GESTIONPRO ADMIN NOT FOUND")
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    return db.query(User).filter(User.id == user_id).first()




def require_user(request: Request, db: Session = Depends(get_db)):

def require_superadmin(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user or user.role != "superadmin":
        raise HTTPException(status_code=403, detail="Accès réservé au Super Admin")
    return user
    user = current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail='Connexion requise')
    return user

def page(request: Request, name: str, user=None, **context):
    return templates.TemplateResponse(name, {'request': request, 'user': user, **context})

@app.get('/', response_class=HTMLResponse)
def home(request: Request, user=Depends(current_user), db: Session=Depends(get_db)):
    if not user:
        return page(request, 'login.html')
    cid = user.company_id
    revenue = db.query(func.coalesce(func.sum(Sale.total), 0)).filter(Sale.company_id == cid).scalar() or 0
    expenses = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(Expense.company_id == cid).scalar() or 0
    products = db.query(Product).filter(Product.company_id == cid).order_by(Product.name).all()
    sales = db.query(Sale).filter(Sale.company_id == cid).order_by(Sale.created_at.desc()).limit(6).all()
    low_stock = sum(1 for p in products if p.quantity <= 5)
    return page(request, 'dashboard.html', user, revenue=revenue, expenses=expenses, profit=revenue-expenses, products_count=len(products), low_stock=low_stock, sales=sales)

@app.get('/register', response_class=HTMLResponse)
def register_page(request: Request):
    return page(request, 'register.html')

@app.post('/register')
def register(request: Request, company_name: str=Form(...), full_name: str=Form(...), email: str=Form(...), password: str=Form(...), db: Session=Depends(get_db)):
    email = email.strip().lower()
    if len(password) < 8:
        return page(request, 'register.html', error='Le mot de passe doit contenir au moins 8 caractères.')
    if db.query(User).filter(User.email == email).first():
        return page(request, 'register.html', error='Cette adresse e-mail est déjà utilisée.')
    company = Company(name=company_name.strip())
    db.add(company); db.flush()
    user = User(company_id=company.id, full_name=full_name.strip(), email=email, password_hash=hash_password(password))
    db.add(user); db.commit()
    request.session['user_id'] = user.id
    return RedirectResponse('/', status_code=303)

@app.post('/login')
def login(request: Request, email: str=Form(...), password: str=Form(...), db: Session=Depends(get_db)):
    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if not user or not (password, user.password_hash):
        return page(request, 'login.html', error='Identifiants incorrects.')
    request.session.clear(); request.session['user_id'] = user.id
    return RedirectResponse('/', status_code=303)

@app.post('/logout')
def logout(request: Request):
    request.session.clear()
    return RedirectResponse('/', status_code=303)

@app.get('/products', response_class=HTMLResponse)
def products_page(request: Request, user=Depends(require_user), db: Session=Depends(get_db)):
    rows = db.query(Product).filter(Product.company_id == user.company_id).order_by(Product.name).all()
    return page(request, 'products.html', user, products=rows)

@app.post('/products')
def add_product(request: Request, name: str=Form(...), sku: str=Form(''), quantity: int=Form(0), unit_price: float=Form(0), user=Depends(require_user), db: Session=Depends(get_db)):
    if quantity < 0 or unit_price < 0: raise HTTPException(400, 'Valeurs négatives interdites')
    db.add(Product(company_id=user.company_id, name=name.strip(), sku=sku.strip(), quantity=quantity, unit_price=unit_price)); db.commit()
    return RedirectResponse('/products', status_code=303)

@app.post('/products/{product_id}/delete')
def delete_product(product_id: int, user=Depends(require_user), db: Session=Depends(get_db)):
    product = db.query(Product).filter(Product.id==product_id, Product.company_id==user.company_id).first()
    if product:
        if db.query(Sale).filter(Sale.product_id==product.id).first():
            raise HTTPException(400, 'Produit déjà vendu : suppression impossible. Conservez-le dans le catalogue.')
        db.delete(product); db.commit()
    return RedirectResponse('/products', status_code=303)

@app.get('/customers', response_class=HTMLResponse)
def customers_page(request: Request, user=Depends(require_user), db: Session=Depends(get_db)):
    rows = db.query(Customer).filter(Customer.company_id==user.company_id).order_by(Customer.name).all()
    return page(request, 'customers.html', user, customers=rows)

@app.post('/customers')
def add_customer(name: str=Form(...), phone: str=Form(''), email: str=Form(''), user=Depends(require_user), db: Session=Depends(get_db)):
    db.add(Customer(company_id=user.company_id, name=name.strip(), phone=phone.strip(), email=email.strip())); db.commit()
    return RedirectResponse('/customers', status_code=303)

@app.get('/sales', response_class=HTMLResponse)
def sales_page(request: Request, user=Depends(require_user), db: Session=Depends(get_db)):
    products = db.query(Product).filter(Product.company_id==user.company_id, Product.quantity>0).order_by(Product.name).all()
    customers = db.query(Customer).filter(Customer.company_id==user.company_id).order_by(Customer.name).all()
    sales = db.query(Sale).filter(Sale.company_id==user.company_id).order_by(Sale.created_at.desc()).limit(100).all()
    return page(request, 'sales.html', user, products=products, customers=customers, sales=sales)

@app.post('/sales')
def add_sale(product_id: int=Form(...), quantity: int=Form(...), customer_id: str=Form(''), user=Depends(require_user), db: Session=Depends(get_db)):
    product = db.query(Product).filter(Product.id==product_id, Product.company_id==user.company_id).first()
    if not product or quantity <= 0 or product.quantity < quantity:
        raise HTTPException(400, 'Produit invalide ou stock insuffisant.')
    customer = None
    if customer_id:
        customer = db.query(Customer).filter(Customer.id==int(customer_id), Customer.company_id==user.company_id).first()
    total = round(product.unit_price * quantity, 2)
    db.add(Sale(company_id=user.company_id, product_id=product.id, customer_id=customer.id if customer else None, quantity=quantity, unit_price=product.unit_price, total=total))
    product.quantity -= quantity
    db.commit()
    return RedirectResponse('/sales', status_code=303)

@app.get('/sales/{sale_id}/invoice', response_class=HTMLResponse)
def sale_invoice(sale_id: int, request: Request, user=Depends(require_user), db: Session=Depends(get_db)):
    sale = db.query(Sale).filter(Sale.id == sale_id, Sale.company_id == user.company_id).first()
    if not sale:
        raise HTTPException(status_code=404, detail='Vente introuvable')
    return page(request, 'invoice.html', user, sale=sale)

@app.get('/expenses', response_class=HTMLResponse)
def expenses_page(request: Request, user=Depends(require_user), db: Session=Depends(get_db)):
    rows = db.query(Expense).filter(Expense.company_id==user.company_id).order_by(Expense.created_at.desc()).all()
    total = sum(x.amount for x in rows)
    return page(request, 'expenses.html', user, expenses=rows, total=total)

@app.post('/expenses')
def add_expense(label: str=Form(...), amount: float=Form(...), category: str=Form('Autre'), user=Depends(require_user), db: Session=Depends(get_db)):
    if amount <= 0: raise HTTPException(400, 'Le montant doit être positif.')
    db.add(Expense(company_id=user.company_id, label=label.strip(), amount=amount, category=category.strip())); db.commit()
    return RedirectResponse('/expenses', status_code=303)
@app.get('/superadmin/companies', response_class=HTMLResponse)
def superadmin_companies(
    request: Request,
    user=Depends(require_superadmin),
    db: Session = Depends(get_db)
):
    companies = db.query(Company).order_by(Company.created_at.desc()).all()
    return page(
        request,
        'superadmin_companies.html',
        user,
        companies=companies
    )
@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}

@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}

@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}

@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}
@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}
@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}
@app.get('/health')
def health():
    return {'status':'ok','app':'GESTIONPRO','version':'0.1.0'}
    
ensure_superadmin()
check_superadmin()









