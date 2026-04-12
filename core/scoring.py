from core.filters import extract_nutrients


def normalize_scores(scored_list):
    if not scored_list:
        return []

    scores = [item[0] for item in scored_list]
    min_score = min(scores)
    max_score = max(scores)

    normalized = []
    if max_score > min_score:
        for raw_score, recipe in scored_list:
            scaled = (raw_score - min_score) / (max_score - min_score) * 100
            recipe["computed_score"] = round(scaled, 2)
            normalized.append((scaled, recipe))
    else:
        for raw_score, recipe in scored_list:
            recipe["computed_score"] = 50.0
            normalized.append((50.0, recipe))

    return normalized


def score(recipes, context):
    scored = []

    avoid_filters = [a.lower() for a in context.get("avoid", []) if isinstance(a, str)]
    goal = context.get("goal")

    for r in recipes:
        score_val = 0.0
        title = (r.get("title", "") or "").lower()
        nutrients = extract_nutrients(r)

        # Ingredient match weight
        for ing in context.get("ingredients", []):
            if isinstance(ing, str) and ing.lower() in title:
                score_val += 15

        # Goal alignment
        if goal == "muscle_gain":
            score_val += nutrients.get("protein", 0) * 2.0
            score_val += max(0.0, 600 - nutrients.get("calories", 0)) * 0.05
        elif goal == "weight_loss":
            score_val += max(0.0, 700 - nutrients.get("calories", 0)) * 0.2
            score_val += max(0.0, 20 - nutrients.get("fat", 0)) * 0.5

        # Nutrition bonus
        if 0 < nutrients.get("calories", 0) <= 500:
            score_val += 15
        if nutrients.get("fat", 0) <= 15:
            score_val += 10
        if nutrients.get("sugar", 0) <= 10:
            score_val += 10

        # Avoid penalty fallback (should be removed by strict filters)
        for avoid in avoid_filters:
            if avoid and avoid in title:
                score_val -= 50

        scored.append((score_val, r))

    normalized = normalize_scores(scored)
    normalized.sort(reverse=True, key=lambda x: x[0])
    return [recipe for _, recipe in normalized]