"""
Smart Spender - Credit Card Decision Engine
CLI entry point for testing recommendations.

Usage:
    python main.py

Set OPENAI_API_KEY in engine/.env (or env var) for natural language parsing.
If not set, falls back to local merchant map only.
"""

import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from data_loader import load_users, load_user_cards, load_cards
from parser import parse_query
from reward_engine import recommend

# Load .env from engine/ directory
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def get_openai_client() -> OpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key.startswith("sk-your"):
        return None
    return OpenAI(api_key=api_key)


def format_response(result: dict) -> str:
    """Format the recommendation into a user-friendly message."""
    if result["suggestion_type"] == "none":
        return f"Sorry, {result.get('message', 'no recommendation available.')}"

    lines = []
    amount = result["amount"]
    merchant = result["merchant"] or result["category"].replace("_", " ").title()

    lines.append(f"💳 Spending ₹{amount:,.0f} on {merchant}")
    lines.append("")

    cards = result["cards"]
    best = cards[0]

    if result["suggestion_type"] == "single":
        lines.append(f"✅ Use: {best['card_name']} ({best['issuer']})")
        lines.append(f"   Savings: ₹{best['reward_value']:,.2f} {best['reward_type']}")
        lines.append(f"   Rate: {best['effective_rate']}%")
        if best["match_type"] == "merchant":
            lines.append(f"   Match: Merchant-specific reward")
        elif best["match_type"] == "category":
            lines.append(f"   Match: Category reward")
        else:
            lines.append(f"   Match: Base reward rate")
        if best["capped"]:
            lines.append(f"   ⚠️  Capped at ₹{best['cap_amount']:,.0f}/{best['cap_period']}")
        lines.append(f"   ℹ️  {best['display_note']}")

    elif result["suggestion_type"] == "dual":
        lines.append("🔀 Two good options:")
        lines.append("")
        for i, card in enumerate(cards):
            prefix = "🥇" if i == 0 else "🥈"
            lines.append(f"{prefix} {card['card_name']} ({card['issuer']})")
            lines.append(f"   Savings: ₹{card['reward_value']:,.2f} {card['reward_type']}")
            lines.append(f"   Rate: {card['effective_rate']}%")
            if card["capped"]:
                lines.append(f"   ⚠️  Capped at ₹{card['cap_amount']:,.0f}/{card['cap_period']}")
            lines.append(f"   ℹ️  {card['display_note']}")
            lines.append("")

        diff = cards[0]["reward_value"] - cards[1]["reward_value"]
        lines.append(f"   Difference is only ₹{diff:,.2f} — pick either!")

    return "\n".join(lines)


def select_user() -> int:
    """Show user list and let user pick."""
    users = load_users()
    user_cards = load_user_cards()
    cards_db = load_cards()

    print("\n👤 Select user:")
    for uid, user in sorted(users.items()):
        card_ids = user_cards.get(uid, [])
        card_names = [cards_db[cid]["card_name"] for cid in card_ids if cid in cards_db]
        print(f"  {uid}. {user['name']} — [{', '.join(card_names)}]")

    while True:
        try:
            choice = int(input("\nEnter user number: ").strip())
            if choice in users:
                return choice
            print("Invalid choice.")
        except (ValueError, EOFError):
            print("Invalid input.")


def main():
    client = get_openai_client()
    if client:
        print("🔑 OpenAI connected — full parsing enabled")
    else:
        print("⚠️  No OpenAI key — using local merchant map only")
        print("   Set OPENAI_API_KEY in engine/.env for natural language parsing\n")

    user_id = select_user()
    users = load_users()
    print(f"\n🎯 Recommending for: {users[user_id]['name']}")
    print("Type a transaction (e.g., 'zomato 800') or 'quit' to exit.\n")

    while True:
        try:
            query = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not query or query.lower() in ("quit", "exit", "q"):
            print("Bye!")
            break

        # Parse the input
        parsed = parse_query(query, client)
        if parsed["amount"] <= 0:
            print("Could not detect amount. Try: 'zomato 800'\n")
            continue

        print(f"   Parsed → merchant: {parsed['merchant'] or '—'}, "
              f"category: {parsed['category']}, amount: ₹{parsed['amount']:,.0f}")
        print()

        # Get recommendation
        result = recommend(
            user_id=user_id,
            merchant=parsed["merchant"],
            category=parsed["category"],
            amount=parsed["amount"],
        )

        print(format_response(result))
        print()


if __name__ == "__main__":
    main()
