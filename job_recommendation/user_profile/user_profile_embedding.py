from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

def build_profile_text(user_profile):
    parts = []

    # Resume (most important)
    parts.append(user_profile["resume_text"])

    # Preferences
    if user_profile["roles"]:
        parts.append(
            "Preferred roles: " + ", ".join(user_profile["roles"])
        )

    if user_profile["skills"]:
        parts.append(
            "Skills: " + ", ".join(user_profile["skills"])
        )

    parts.append(
        f"Experience: {user_profile['experience_years']} years"
    )

    if user_profile["locations"]:
        parts.append(
            "Preferred locations: " + ", ".join(user_profile["locations"])
        )

    parts.append(
        f"Expected CTC between {user_profile['ctc_min']} and {user_profile['ctc_max']} LPA"
    )

    return ". ".join(parts)


def embed_user_profile(user_profile):
    profile_text = build_profile_text(user_profile)

    embedding = model.encode(
        [profile_text],
        normalize_embeddings=True
    )

    return embedding
