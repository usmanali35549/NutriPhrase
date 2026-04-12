def health_score(context):
    score = 50
    bad_foods = ["pizza", "burger", "soda", "chips"]
    
    for ingredient in context.get("ingredients", []):
        if ingredient.lower() in bad_foods:
            score -= 10
    
    # Bonus for healthy mentions
    healthy = ["vegetable", "fruit", "salad", "fish"]
    for h in healthy:
        if h in " ".join(context.get("ingredients", [])):
            score += 5
    
    return max(0, min(100, score))

def suggestion(score):
    if score < 40:
        return "Improve your diet with more veggies."
    elif score < 70:
        return "You're doing okay; keep going."
    return "Great diet! Excellent choices."