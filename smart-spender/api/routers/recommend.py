from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.schemas.request import RecommendRequest
from api.schemas.response import RecommendResponse, CardRecommendation
from api.services.parser import parse_query
from api.services.reward_engine import recommend

router = APIRouter(prefix="/recommend", tags=["recommend"])

# OpenAI client is lazily initialized in main.py and stored here
_openai_client = None


def set_openai_client(client):
    global _openai_client
    _openai_client = client


@router.post("", response_model=RecommendResponse)
def get_recommendation(req: RecommendRequest, db: Session = Depends(get_db)):
    parsed = parse_query(req.query, _openai_client)

    result = recommend(
        user_id=req.user_id,
        merchant=parsed["merchant"],
        category=parsed["category"],
        amount=parsed["amount"],
        db=db,
        return_all=getattr(req, "return_all", False),
    )

    cards = [CardRecommendation(**c) for c in result["cards"]]

    return RecommendResponse(
        cards=cards,
        suggestion_type=result["suggestion_type"],
        amount=result["amount"],
        merchant=result["merchant"],
        category=result["category"],
        message=result.get("message", ""),
    )
