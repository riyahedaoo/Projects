from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.db.models import Card, UserTransaction
from api.schemas.request import LogTransactionRequest
from api.schemas.response import TransactionOut

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/user/{user_id}", response_model=list[TransactionOut])
def get_user_transactions(
    user_id: int,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    txns = (
        db.query(UserTransaction)
        .filter(UserTransaction.user_id == user_id)
        .order_by(UserTransaction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    card_cache: dict[int, Card] = {}
    result = []
    for txn in txns:
        if txn.card_id not in card_cache:
            card_cache[txn.card_id] = db.query(Card).filter(Card.id == txn.card_id).first()
        card = card_cache[txn.card_id]
        result.append(TransactionOut(
            id=txn.id,
            card_id=txn.card_id,
            card_name=card.card_name if card else f"Card {txn.card_id}",
            merchant=txn.merchant or "",
            category=txn.category,
            amount=txn.amount,
            reward_earned=txn.reward_earned,
            reward_type=txn.reward_type or "",
            created_at=txn.created_at,
        ))
    return result


@router.post("", response_model=TransactionOut)
def log_transaction(req: LogTransactionRequest, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == req.card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    txn = UserTransaction(
        user_id=req.user_id,
        card_id=req.card_id,
        merchant=req.merchant,
        category=req.category,
        amount=req.amount,
        reward_earned=req.reward_earned,
        reward_type=req.reward_type,
        created_at=date.today(),
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)

    return TransactionOut(
        id=txn.id,
        card_id=txn.card_id,
        card_name=card.card_name,
        merchant=txn.merchant or "",
        category=txn.category,
        amount=txn.amount,
        reward_earned=txn.reward_earned,
        reward_type=txn.reward_type or "",
        created_at=txn.created_at,
    )
