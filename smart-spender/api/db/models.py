from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, ForeignKey, Text
)
from sqlalchemy.orm import relationship

from api.db.database import Base


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True)
    card_name = Column(String, nullable=False)
    issuer = Column(String, nullable=False)
    network = Column(String, nullable=False)
    card_type = Column(String, nullable=False)
    variant = Column(String)
    joining_fee = Column(Float, default=0)
    annual_fee = Column(Float, default=0)
    reward_type = Column(String)
    base_reward_rate = Column(Float)
    foreign_currency_markup = Column(Float)
    interest_rate_monthly = Column(Float)
    interest_rate_annual = Column(Float)
    min_income_required = Column(Float)
    is_lifetime_free = Column(Boolean, default=False)

    rewards = relationship("CardReward", back_populates="card")
    milestones = relationship("CardMilestone", back_populates="card")
    fee_rules = relationship("CardFeeRule", back_populates="card")
    lounge_access = relationship("CardLoungeAccess", back_populates="card")


class CardReward(Base):
    __tablename__ = "card_rewards"

    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    category = Column(String, nullable=False)
    merchant = Column(String, default="")
    reward_type = Column(String, nullable=False)
    reward_rate = Column(Float, nullable=False)
    is_excluded = Column(Boolean, default=False)
    cap_amount = Column(Float, nullable=True)
    cap_period = Column(String, nullable=True)
    combined_cap_group = Column(String, nullable=True)
    condition = Column(String, nullable=True)
    min_txn_amount = Column(Float, nullable=True)
    display_note = Column(Text, default="")

    card = relationship("Card", back_populates="rewards")


class CardMilestone(Base):
    __tablename__ = "card_milestones"

    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    milestone_type = Column(String, nullable=False)
    spend_threshold = Column(Float, nullable=False)
    period = Column(String, nullable=False)
    reward_type = Column(String)
    reward_value = Column(Float)
    reward_currency = Column(String)
    is_progressive = Column(Boolean, default=False)
    progress_trackable = Column(Boolean, default=True)
    display_note = Column(Text, default="")

    card = relationship("Card", back_populates="milestones")


class CardFeeRule(Base):
    __tablename__ = "card_fee_rules"

    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    fee_type = Column(String, nullable=False)
    fee_amount = Column(Float, nullable=False)
    waiver_spend_threshold = Column(Float, default=0)
    waiver_period = Column(String, nullable=True)
    waiver_description = Column(Text, default="")

    card = relationship("Card", back_populates="fee_rules")


class CardLoungeAccess(Base):
    __tablename__ = "card_lounge_access"

    id = Column(Integer, primary_key=True)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    lounge_type = Column(String, nullable=False)
    lounge_network = Column(String)
    complimentary_visits_per_year = Column(Integer)
    visits_per_quarter = Column(Integer)
    is_unlimited = Column(Boolean, default=False)
    spend_threshold_for_access = Column(Float, default=0)
    spend_threshold_period = Column(String, nullable=True)
    guest_visits_per_year = Column(Integer, default=0)
    requires_priority_pass = Column(Boolean, default=False)
    display_note = Column(Text, default="")

    card = relationship("Card", back_populates="lounge_access")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=True)
    created_at = Column(Date)

    cards = relationship("UserCard", back_populates="user")
    transactions = relationship("UserTransaction", back_populates="user")
    lounge_visits = relationship("UserLoungeVisit", back_populates="user")


class UserCard(Base):
    __tablename__ = "user_cards"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    is_primary = Column(Boolean, default=False)
    added_at = Column(Date)

    user = relationship("User", back_populates="cards")
    card = relationship("Card")


class UserTransaction(Base):
    __tablename__ = "user_transactions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    merchant = Column(String, default="")
    category = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    reward_earned = Column(Float, default=0)
    reward_type = Column(String, default="")
    created_at = Column(Date)

    user = relationship("User", back_populates="transactions")
    card = relationship("Card")


class UserLoungeVisit(Base):
    __tablename__ = "user_lounge_visits"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    card_id = Column(Integer, ForeignKey("cards.id"), nullable=False)
    lounge_type = Column(String, nullable=False)
    lounge_name = Column(String, default="")
    airport_code = Column(String, default="")
    visit_date = Column(Date)
    quarter = Column(String)

    user = relationship("User", back_populates="lounge_visits")
    card = relationship("Card")
