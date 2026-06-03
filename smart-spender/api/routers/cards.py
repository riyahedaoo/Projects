from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.db.models import Card, UserCard
from api.schemas.request import AddCardRequest
from api.schemas.response import CardOut, UserCardOut

router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("", response_model=list[CardOut])
def list_all_cards(db: Session = Depends(get_db)):
    return db.query(Card).all()


@router.get("/user/{user_id}", response_model=list[UserCardOut])
def get_user_cards(user_id: int, db: Session = Depends(get_db)):
    user_cards = db.query(UserCard).filter(UserCard.user_id == user_id).all()
    result = []
    for uc in user_cards:
        card = db.query(Card).filter(Card.id == uc.card_id).first()
        result.append(UserCardOut(
            id=uc.id,
            card_id=uc.card_id,
            card_name=card.card_name if card else f"Card {uc.card_id}",
            issuer=card.issuer if card else "",
            is_primary=uc.is_primary,
            added_at=uc.added_at,
        ))
    return result


@router.post("/user", response_model=UserCardOut)
def add_user_card(req: AddCardRequest, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == req.card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    existing = (
        db.query(UserCard)
        .filter(UserCard.user_id == req.user_id, UserCard.card_id == req.card_id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="User already has this card")

    uc = UserCard(
        user_id=req.user_id,
        card_id=req.card_id,
        is_primary=req.is_primary,
        added_at=date.today(),
    )
    db.add(uc)
    db.commit()
    db.refresh(uc)

    return UserCardOut(
        id=uc.id,
        card_id=uc.card_id,
        card_name=card.card_name,
        issuer=card.issuer,
        is_primary=uc.is_primary,
        added_at=uc.added_at,
    )


@router.delete("/user/{user_id}/{card_id}")
def remove_user_card(user_id: int, card_id: int, db: Session = Depends(get_db)):
    uc = (
        db.query(UserCard)
        .filter(UserCard.user_id == user_id, UserCard.card_id == card_id)
        .first()
    )
    if not uc:
        raise HTTPException(status_code=404, detail="User card not found")
    db.delete(uc)
    db.commit()
    return {"detail": "Card removed"}


@router.put("/user/{user_id}/{card_id}/primary")
def set_primary_card(user_id: int, card_id: int, db: Session = Depends(get_db)):
    uc = (
        db.query(UserCard)
        .filter(UserCard.user_id == user_id, UserCard.card_id == card_id)
        .first()
    )
    if not uc:
        raise HTTPException(status_code=404, detail="User card not found")
    
    # Remove primary from all other cards for this user
    db.query(UserCard).filter(UserCard.user_id == user_id).update({"is_primary": False})
    
    # Set this card as primary
    uc.is_primary = True
    db.commit()
    
    return {"detail": "Primary card updated"}
