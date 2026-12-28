from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Customer, User, ensure_utc, utcnow
from app.routers.tickets import serialize_ticket_summary
from app.schemas import CustomerCreate, CustomerOut, CustomerUpdate
from app.security import get_current_user

router = APIRouter(prefix="/api/customers", tags=["Customers"])


def _to_customer_out(c: Customer) -> CustomerOut:
    return CustomerOut(
        id=c.id,
        full_name=c.full_name,
        email=c.email,
        phone=c.phone,
        account_number=c.account_number,
        area=c.area,
        address=c.address,
        plan_name=c.plan_name,
        created_at=ensure_utc(c.created_at) or utcnow(),
        ticket_count=len(c.tickets),
        open_ticket_count=sum(1 for t in c.tickets if t.status != "Resolved"),
    )


@router.get("", response_model=list[CustomerOut])
def list_customers(
    search: str | None = Query(default=None),
    area: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[CustomerOut]:
    query = db.query(Customer).options(joinedload(Customer.tickets))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Customer.full_name.ilike(term),
                Customer.email.ilike(term),
                Customer.phone.ilike(term),
                Customer.account_number.ilike(term),
                Customer.area.ilike(term),
            )
        )
    if area and area != "All":
        query = query.filter(Customer.area == area)
    customers = query.order_by(Customer.full_name.asc()).all()
    return [_to_customer_out(c) for c in customers]


@router.post("", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> CustomerOut:
    email_norm = payload.email.strip().lower() if payload.email else None
    if email_norm and db.query(Customer).filter(Customer.email == email_norm).first():
        raise HTTPException(status_code=409, detail="Customer email already exists")

    last = db.query(Customer).order_by(Customer.id.desc()).first()
    account_number = payload.account_number or f"ISP-{(last.id + 1001) if last else 1001}"

    customer = Customer(
        full_name=payload.full_name.strip(),
        email=email_norm,
        phone=payload.phone.strip(),
        account_number=account_number,
        area=payload.area.strip(),
        address=payload.address.strip() if payload.address else None,
        plan_name=payload.plan_name.strip() if payload.plan_name else None,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return _to_customer_out(customer)


@router.get("/{customer_id}")
def get_customer_detail(
    customer_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    customer = (
        db.query(Customer)
        .options(joinedload(Customer.tickets))
        .filter(Customer.id == customer_id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    tickets = sorted(customer.tickets, key=lambda t: ensure_utc(t.created_at) or utcnow(), reverse=True)
    return {
        "customer": _to_customer_out(customer).model_dump(),
        "tickets": [serialize_ticket_summary(t).model_dump() for t in tickets],
    }


@router.patch("/{customer_id}", response_model=CustomerOut)
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> CustomerOut:
    customer = db.get(Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    for field in ("full_name", "phone", "area", "address", "plan_name"):
        val = getattr(payload, field)
        if val is not None:
            setattr(customer, field, val.strip())
    if payload.email is not None:
        customer.email = payload.email.strip().lower()
    db.commit()
    db.refresh(customer)
    return _to_customer_out(customer)
