UNHEALTHY_MAP = {
    "fried": ["fried", "deep fried", "crispy"],
    "sugar": ["sugar", "sweet", "dessert", "cake", "donut", "pastry"],
    "junk": ["burger", "pizza", "fries", "chips", "hotdog"]
}


def extract_nutrients(recipe):
    """Safely parse the key macros from a Spoonacular recipe payload."""
    data = {"protein": 0.0, "calories": 0.0, "fat": 0.0, "sugar": 0.0}
    nutrients = []

    if not isinstance(recipe, dict):
        return data

    try:
        nutrients = recipe.get("nutrition", {}).get("nutrients", []) or []
    except Exception as e:
        print("extract_nutrients error:", e)
        nutrients = []

    for n in nutrients:
        name = (n.get("name", "") or "").lower()
        try:
            amount = float(n.get("amount", 0) or 0)
        except Exception:
            amount = 0.0

        if "protein" in name:
            data["protein"] = amount
        elif "calories" in name or "energy" in name:
            data["calories"] = amount
        elif "fat" in name:
            data["fat"] = amount
        elif "sugar" in name:
            data["sugar"] = amount

    return data


def _collect_avoid_terms(context):
    # category expansion: if user avoids category, remove related keywords
    avoid_set = set([x.lower() for x in context.get("avoid", []) if isinstance(x, str)])

    for category, keywords in UNHEALTHY_MAP.items():
        if category in avoid_set:
            avoid_set.update(keywords)

    # explicitly include mapped synonyms
    for token in list(avoid_set):
        for category, keywords in UNHEALTHY_MAP.items():
            if token in keywords:
                avoid_set.update(keywords)

    return avoid_set


def apply_filters(recipes, context):
    """Apply hard filters and soft tag reasons to recipes."""
    filtered = []
    explanations = {}

    avoid_terms = _collect_avoid_terms(context)
    goal = context.get("goal")

    for r in recipes:
        title = (r.get("title", "") or "").lower()

        # HARD CONSTRAINT: remove forbidden terms from titles/ingredients
        reject = False
        for avoid in avoid_terms:
            if avoid and avoid in title:
                reject = True
                break

        # also inspect ingredient names if available
        for ingredient in (r.get("extendedIngredients", []) or []):
            if not isinstance(ingredient, dict):
                continue
            name = (ingredient.get("name", "") or "").lower()
            for avoid in avoid_terms:
                if avoid and avoid in name:
                    reject = True
                    break
            if reject:
                break

        if reject:
            continue

        nutrients = extract_nutrients(r)

        reasons = []
        if nutrients["protein"] >= 20:
            reasons.append("High protein")
        if nutrients["calories"] <= 450:
            reasons.append("Low calorie")
        if nutrients["sugar"] <= 10:
            reasons.append("Low sugar")

        # goal awareness for filter explanation
        if goal == "weight_loss" and nutrients["calories"] > 650:
            reasons.append("Higher calorie than ideal for weight loss")
        if goal == "muscle_gain" and nutrients["protein"] < 18:
            reasons.append("May be lower protein for muscle goals")

        # Add fallback balanced reason so every recipe has an explanation.
        explanations[r.get("id", "unknown")] = ", ".join(reasons) or "Balanced"

        filtered.append(r)

    return filtered, explanations