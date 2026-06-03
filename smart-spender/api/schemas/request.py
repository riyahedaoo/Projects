from pydantic import BaseModel


class RecommendRequest(BaseModel):
    user_id: int
    query: str
    return_all: bool = False


class AddCardRequest(BaseModel):
    user_id: int
    card_id: int
    is_primary: bool = False


class LogTransactionRequest(BaseModel):
    user_id: int
    card_id: int
    merchant: str = ""
    category: str
    amount: float
    reward_earned: float = 0
    reward_type: str = ""


class LogLoungeVisitRequest(BaseModel):
    user_id: int
    card_id: int
    lounge_type: str
    lounge_name: str = ""
    airport_code: str = ""
