from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.db.database import get_db
from api.db.models import User
from api.schemas.response import (
    InsightsResponse, MilestoneProgress, CapUsage,
    LoungeStatus, SpendingSummary,
)
from api.services.insights_engine import (
    get_milestone_progress, get_cap_usage,
    get_lounge_status, get_spending_summary,
)

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/user/{user_id}", response_model=InsightsResponse)
def get_user_insights(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    milestones = [MilestoneProgress(**m) for m in get_milestone_progress(user_id, db)]
    caps = [CapUsage(**c) for c in get_cap_usage(user_id, db)]
    lounges = [LoungeStatus(**l) for l in get_lounge_status(user_id, db)]
    summary = SpendingSummary(**get_spending_summary(user_id, db))

    return InsightsResponse(
        milestones=milestones,
        cap_usage=caps,
        lounge_status=lounges,
        spending_summary=summary,
    )


@router.get("/user/{user_id}/milestones", response_model=list[MilestoneProgress])
def get_milestones(user_id: int, db: Session = Depends(get_db)):
    return [MilestoneProgress(**m) for m in get_milestone_progress(user_id, db)]


@router.get("/user/{user_id}/caps", response_model=list[CapUsage])
def get_caps(user_id: int, db: Session = Depends(get_db)):
    return [CapUsage(**c) for c in get_cap_usage(user_id, db)]


@router.get("/user/{user_id}/lounges", response_model=list[LoungeStatus])
def get_lounges(user_id: int, db: Session = Depends(get_db)):
    return [LoungeStatus(**l) for l in get_lounge_status(user_id, db)]


@router.get("/user/{user_id}/spending", response_model=SpendingSummary)
def get_spending(user_id: int, db: Session = Depends(get_db)):
    return SpendingSummary(**get_spending_summary(user_id, db))
