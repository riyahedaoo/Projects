"""
Known merchant → category mapping.
Checked first before calling OpenAI, to save cost and latency.
Keys are lowercase. Values are normalized category strings matching card_rewards.csv.
"""

MERCHANT_CATEGORY_MAP = {
    # Food & Dining
    "zomato": "food_dining",
    "swiggy": "food_dining",
    "dominos": "food_dining",
    "mcdonalds": "food_dining",
    "starbucks": "food_dining",
    "pizza hut": "food_dining",
    "burger king": "food_dining",
    "kfc": "food_dining",
    "barbeque nation": "food_dining",
    "eazydiner": "food_dining",
    "dineout": "food_dining",

    # Shopping - Online
    "amazon": "shopping_online",
    "flipkart": "shopping_online",
    "myntra": "shopping_online",
    "nykaa": "shopping_online",
    "ajio": "shopping_online",
    "meesho": "shopping_online",
    "tata neu": "shopping_online",
    "bigbasket": "shopping_online",
    "blinkit": "shopping_online",
    "zepto": "shopping_online",
    "jiomart": "shopping_online",
    "tata cliq": "shopping_online",
    "snapdeal": "shopping_online",
    "croma": "shopping_online",

    # Shopping - Offline
    "reliance digital": "shopping_offline",
    "marks & spencer": "shopping_offline",
    "westside": "shopping_offline",
    "dmart": "shopping_offline",
    "lifestyle": "shopping_offline",
    "shoppers stop": "shopping_offline",
    "pantaloons": "shopping_offline",
    "central": "shopping_offline",

    # Travel
    "uber": "travel",
    "ola": "travel",
    "rapido": "travel",
    "cleartrip": "travel",
    "makemytrip": "travel",
    "goibibo": "travel",
    "easemytrip": "travel",
    "yatra": "travel",
    "irctc": "travel",
    "air india": "travel",
    "indigo": "travel",
    "vistara": "travel",
    "spicejet": "travel",

    # Fuel
    "hp": "fuel",
    "hpcl": "fuel",
    "indian oil": "fuel",
    "iocl": "fuel",
    "bharat petroleum": "fuel",
    "bpcl": "fuel",
    "shell": "fuel",
    "petrol": "fuel",
    "fuel": "fuel",

    # Utilities
    "electricity": "utilities",
    "water bill": "utilities",
    "gas bill": "utilities",
    "broadband": "utilities",
    "jio": "utilities",
    "airtel": "utilities",
    "vi": "utilities",
    "bsnl": "utilities",
    "dth": "utilities",
    "tata play": "utilities",
    "google pay": "utilities",

    # Entertainment
    "netflix": "entertainment",
    "hotstar": "entertainment",
    "disney+": "entertainment",
    "prime video": "entertainment",
    "spotify": "entertainment",
    "bookmyshow": "entertainment",
    "pvr": "entertainment",
    "inox": "entertainment",
    "youtube premium": "entertainment",
    "sony liv": "entertainment",
    "zee5": "entertainment",
}

# Merchant name normalization: maps common aliases to canonical merchant names
# used in card_rewards.csv
MERCHANT_ALIASES = {
    "book my show": "BookMyShow",
    "bookmyshow": "BookMyShow",
    "bms": "BookMyShow",
    "amazon": "Amazon",
    "flipkart": "Flipkart",
    "myntra": "Myntra",
    "nykaa": "Nykaa",
    "swiggy": "Swiggy",
    "zomato": "Zomato",
    "uber": "Uber",
    "ola": "Ola",
    "cleartrip": "Cleartrip",
    "pvr": "PVR",
    "tata neu": "Tata Neu",
    "bigbasket": "BigBasket",
    "air india": "Air India",
    "westside": "Westside",
    "reliance digital": "Reliance Digital",
    "marks & spencer": "Marks & Spencer",
}


def lookup_merchant(merchant_name: str) -> dict | None:
    """
    Look up a merchant in the known map.
    Returns {"merchant": canonical_name, "category": category} or None.
    """
    key = merchant_name.strip().lower()
    category = MERCHANT_CATEGORY_MAP.get(key)
    if category is None:
        return None
    canonical = MERCHANT_ALIASES.get(key, merchant_name.strip().title())
    return {"merchant": canonical, "category": category}
