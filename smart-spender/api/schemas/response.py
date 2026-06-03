from pydantic import BaseModel
from datetime import date


class CardOut(BaseModel):
    id: int
    card_name: str
    issuer: str
    network: str
    card_type: str
    annual_fee: float
    reward_type: str
    base_reward_rate: float | None
    is_lifetime_free: bool

    class Config:
        from_attributes = True


class CardRecommendation(BaseModel):
    card_id: int
    card_name: str
    issuer: str
    reward_value: float
    reward_type: str
    effective_rate: float
    match_type: str
    display_note: str
    capped: bool
    cap_amount: float | None = None
    cap_period: str | None = None


class RecommendResponse(BaseModel):
    cards: list[CardRecommendation]
    suggestion_type: str
    amount: float
    merchant: str
    category: str
    message: str = ""


class UserCardOut(BaseModel):
    id: int
    card_id: int
    card_name: str
    issuer: str
    is_primary: bool
    added_at: date | None

    class Config:
        from_attributes = True


class TransactionOut(BaseModel):
    id: int
    card_id: int
    card_name: str
    merchant: str
    category: str
    amount: float
    reward_earned: float
    reward_type: str
    created_at: date | None

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    name: str | None
    email: str | None
    phone: str | None

    class Config:
        from_attributes = True


class MilestoneProgress(BaseModel):
    card_id: int
    card_name: str
    milestone_type: str
    spend_threshold: float
    period: str
    current_spend: float
    progress_pct: float
    remaining: float
    reward_value: float
    reward_currency: str
    display_note: str


class CapUsage(BaseModel):
    card_id: int
    card_name: str
    category: str
    merchant: str
    cap_amount: float
    cap_period: str
    used: float
    remaining: float
    display_note: str


class LoungeStatus(BaseModel):
    card_id: int
    card_name: str
    lounge_type: str
    lounge_network: str
    total_visits: int
    used_visits: int
    remaining_visits: int | None
    is_unlimited: bool
    display_note: str


class SpendingSummary(BaseModel):
    total_spent: float
    total_rewards: float
    by_category: dict[str, float]
    by_card: dict[str, float]
    transaction_count: int


class InsightsResponse(BaseModel):
    milestones: list[MilestoneProgress]
    cap_usage: list[CapUsage]
    lounge_status: list[LoungeStatus]
    spending_summary: SpendingSummary
