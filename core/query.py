STOPWORDS = set(['i','me','my','we','us','our','want','need','have','food','eat','eating','and','or','the','a','an','in','on','for','with','that','this','it','of'])


def build_query(context):
    """Build query from preferences + goal intent with clear fallbacks."""
    if not isinstance(context, dict):
        raise ValueError("Context must be a dict")

    preferences = []
    for pref in context.get("preferences", []):
        if isinstance(pref, str) and pref.strip():
            p_norm = pref.lower().strip()
            if p_norm not in preferences:
                preferences.append(p_norm)

    goal = context.get("goal")

    query_parts = []
    query_parts.extend(preferences)

    if goal == "weight_loss" and "low calorie" not in query_parts:
        query_parts.append("low calorie")
    elif goal == "muscle_gain" and "high protein" not in query_parts:
        query_parts.append("high protein")

    # final unique query tokens
    unique_parts = []
    for part in query_parts:
        if part not in unique_parts:
            unique_parts.append(part)

    if not unique_parts:
        query = "healthy recipes"
    else:
        query = " ".join(unique_parts) + " recipes"

    print("FINAL QUERY:", query)
    return query