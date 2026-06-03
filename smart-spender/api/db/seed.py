"""
Seed the SQLite database from CSV files.
Run once on first startup or when data needs to be refreshed.
"""

import csv
from datetime import date
from pathlib import Path

from sqlalchemy.orm import Session

from api.config import DATA_DIR
from api.db.database import engine, SessionLocal
from api.db.models import (
    Base, Card, CardReward, CardMilestone, CardFeeRule, CardLoungeAccess,
    User, UserCard, UserTransaction, UserLoungeVisit,
)


def _read_csv(filename: str) -> list[dict]:
    filepath = DATA_DIR / filename
    with open(filepath, "r") as f:
        return list(csv.DictReader(f))


def _parse_bool(val: str) -> bool:
    return val.strip().lower() in ("true", "1", "yes")


def _parse_float(val: str) -> float | None:
    val = val.strip()
    if not val:
        return None
    try:
        return float(val)
    except ValueError:
        return None


def _parse_int(val: str) -> int | None:
    val = val.strip()
    if not val:
        return None
    try:
        return int(val)
    except ValueError:
        return None


def _parse_date(val: str) -> date | None:
    val = val.strip()
    if not val:
        return None
    return date.fromisoformat(val)


def seed_cards(db: Session):
    for r in _read_csv("cards.csv"):
        db.add(Card(
            id=int(r["id"]),
            card_name=r["card_name"],
            issuer=r["issuer"],
            network=r["network"],
            card_type=r["card_type"],
            variant=r.get("variant", ""),
            joining_fee=_parse_float(r["joining_fee"]) or 0,
            annual_fee=_parse_float(r["annual_fee"]) or 0,
            reward_type=r.get("reward_type", ""),
            base_reward_rate=_parse_float(r["base_reward_rate"]),
            foreign_currency_markup=_parse_float(r["foreign_currency_markup"]),
            interest_rate_monthly=_parse_float(r["interest_rate_monthly"]),
            interest_rate_annual=_parse_float(r["interest_rate_annual"]),
            min_income_required=_parse_float(r["min_income_required"]),
            is_lifetime_free=_parse_bool(r["is_lifetime_free"]),
        ))
    db.commit()


def seed_card_rewards(db: Session):
    for r in _read_csv("card_rewards.csv"):
        db.add(CardReward(
            id=int(r["id"]),
            card_id=int(r["card_id"]),
            category=r["category"].strip(),
            merchant=r["merchant"].strip() if r["merchant"] else "",
            reward_type=r["reward_type"].strip(),
            reward_rate=float(r["reward_rate"]),
            is_excluded=_parse_bool(r["is_excluded"]),
            cap_amount=_parse_float(r["cap_amount"]),
            cap_period=r["cap_period"].strip() if r.get("cap_period", "").strip() else None,
            combined_cap_group=r["combined_cap_group"].strip() if r.get("combined_cap_group", "").strip() else None,
            condition=r["condition"].strip() if r.get("condition", "").strip() else None,
            min_txn_amount=_parse_float(r.get("min_txn_amount", "")),
            display_note=r.get("display_note", "").strip(),
        ))
    db.commit()


def seed_card_milestones(db: Session):
    for r in _read_csv("card_milestones.csv"):
        db.add(CardMilestone(
            id=int(r["id"]),
            card_id=int(r["card_id"]),
            milestone_type=r["milestone_type"],
            spend_threshold=float(r["spend_threshold"]),
            period=r["period"],
            reward_type=r["reward_type"],
            reward_value=float(r["reward_value"]),
            reward_currency=r.get("reward_currency", "INR"),
            is_progressive=_parse_bool(r.get("is_progressive", "false")),
            progress_trackable=_parse_bool(r.get("progress_trackable", "true")),
            display_note=r.get("display_note", ""),
        ))
    db.commit()


def seed_card_fee_rules(db: Session):
    for r in _read_csv("card_fee_rules.csv"):
        db.add(CardFeeRule(
            id=int(r["id"]),
            card_id=int(r["card_id"]),
            fee_type=r["fee_type"],
            fee_amount=float(r["fee_amount"]),
            waiver_spend_threshold=_parse_float(r["waiver_spend_threshold"]) or 0,
            waiver_period=r["waiver_period"].strip() if r.get("waiver_period", "").strip() else None,
            waiver_description=r.get("waiver_description", ""),
        ))
    db.commit()


def seed_card_lounge_access(db: Session):
    for r in _read_csv("card_lounge_access.csv"):
        db.add(CardLoungeAccess(
            id=int(r["id"]),
            card_id=int(r["card_id"]),
            lounge_type=r["lounge_type"],
            lounge_network=r.get("lounge_network", ""),
            complimentary_visits_per_year=_parse_int(r["complimentary_visits_per_year"]),
            visits_per_quarter=_parse_int(r["visits_per_quarter"]),
            is_unlimited=_parse_bool(r.get("is_unlimited", "false")),
            spend_threshold_for_access=_parse_float(r["spend_threshold_for_access"]) or 0,
            spend_threshold_period=r.get("spend_threshold_period", "").strip() or None,
            guest_visits_per_year=_parse_int(r["guest_visits_per_year"]) or 0,
            requires_priority_pass=_parse_bool(r.get("requires_priority_pass", "false")),
            display_note=r.get("display_note", ""),
        ))
    db.commit()


def seed_users(db: Session):
    for r in _read_csv("users.csv"):
        db.add(User(
            id=int(r["id"]),
            name=r["name"],
            email=r["email"],
            created_at=_parse_date(r["created_at"]),
        ))
    db.commit()


def seed_user_cards(db: Session):
    for r in _read_csv("user_cards.csv"):
        db.add(UserCard(
            id=int(r["id"]),
            user_id=int(r["user_id"]),
            card_id=int(r["card_id"]),
            is_primary=_parse_bool(r["is_primary"]),
            added_at=_parse_date(r["added_at"]),
        ))
    db.commit()


def seed_user_transactions(db: Session):
    for r in _read_csv("user_transactions.csv"):
        db.add(UserTransaction(
            id=int(r["id"]),
            user_id=int(r["user_id"]),
            card_id=int(r["card_id"]),
            merchant=r.get("merchant", "").strip(),
            category=r["category"].strip(),
            amount=float(r["amount"]),
            reward_earned=float(r["reward_earned"]),
            reward_type=r.get("reward_type", "").strip(),
            created_at=_parse_date(r["created_at"]),
        ))
    db.commit()


def seed_user_lounge_visits(db: Session):
    for r in _read_csv("user_lounge_visits.csv"):
        db.add(UserLoungeVisit(
            id=int(r["id"]),
            user_id=int(r["user_id"]),
            card_id=int(r["card_id"]),
            lounge_type=r["lounge_type"],
            lounge_name=r.get("lounge_name", ""),
            airport_code=r.get("airport_code", ""),
            visit_date=_parse_date(r["visit_date"]),
            quarter=r.get("quarter", ""),
        ))
    db.commit()


def seed_all():
    """Drop all tables, recreate, and seed from CSVs."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_cards(db)
        seed_card_rewards(db)
        seed_card_milestones(db)
        seed_card_fee_rules(db)
        seed_card_lounge_access(db)
        seed_users(db)
        seed_user_cards(db)
        seed_user_transactions(db)
        seed_user_lounge_visits(db)
        print("Database seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
