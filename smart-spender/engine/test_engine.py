"""Quick test to verify the engine works correctly."""

from data_loader import load_cards, load_card_rewards, load_user_cards, load_users
from parser import parse_with_local
from reward_engine import recommend

# Test parsing
print("=== Parser Tests ===")
tests = ["zomato 800", "amazon 5000", "uber 350", "swiggy 1200", "netflix 499"]
for t in tests:
    r = parse_with_local(t)
    print(f"  {t:20s} -> {r}")

print()
users = load_users()
user_cards = load_user_cards()
cards = load_cards()

for uid in sorted(users.keys()):
    name = users[uid]["name"]
    cids = user_cards.get(uid, [])
    cnames = [cards[c]["card_name"] for c in cids]
    print(f"=== {name} ({', '.join(cnames)}) ===")
    queries = [
        ("zomato 800", "Zomato", "food_dining", 800),
        ("amazon 5000", "Amazon", "shopping_online", 5000),
        ("uber 350", "Uber", "travel", 350),
        ("swiggy 1200", "Swiggy", "food_dining", 1200),
    ]
    for query, merchant, category, amount in queries:
        result = recommend(uid, merchant, category, amount)
        if result["cards"]:
            best = result["cards"][0]
            line = f"{best['card_name']:25s} Rs {best['reward_value']:8.2f} ({best['effective_rate']}% {best['reward_type']})"
            print(f"  {query:20s} -> {line}")
            if result["suggestion_type"] == "dual":
                s = result["cards"][1]
                line2 = f"{s['card_name']:25s} Rs {s['reward_value']:8.2f} ({s['effective_rate']}% {s['reward_type']})"
                print(f"  {'':20s}    {line2}")
        else:
            print(f"  {query:20s} -> No recommendation")
    print()
