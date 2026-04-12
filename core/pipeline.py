from core.nlp import extract_context
from core.query import build_query
from services.recipe_service import fetch_recipes
from core.filters import apply_filters
from core.scoring import score
from core.health import health_score, suggestion
from services.db import save_history


def condition_foods(context):
    foods = {
        "thyroid": ["Seafood", "Eggs", "Dairy", "Nuts", "Whole grains"],
        "diabetes": ["Leafy greens", "Berries", "Nuts", "Whole grains", "Fish"]
    }
    result = {}
    for cond in context.get("conditions", []):
        if cond in foods:
            result[cond] = foods[cond]
    return result


def run_pipeline(text):
    """Core end-to-end pipeline orchestration."""
    if not isinstance(text, str) or not text.strip():
        return {"error": "Please describe your diet in the input string."}

    context = extract_context(text)
    query = build_query(context)
    print("CONTEXT:", context)
    print("QUERY:", query)

    recipes = fetch_recipes(query)
    if not recipes:
        return {"error": "No recipes available from the provider. Please try again later."}

    is_fallback = bool(recipes and all(str(r.get("id", "")).startswith("fallback") for r in recipes))
    print("Recipes fetched:", len(recipes), "source:", "fallback" if is_fallback else "spoonacular")

    filtered, explanations = apply_filters(recipes, context)
    print("Recipes after filtering:", len(filtered))

    if not filtered:
        healthy_fallback = fetch_recipes("healthy recipes")
        filtered, explanations = apply_filters(healthy_fallback, context)
        if not filtered:
            return {"message": "No recipes match your restrictions. Try adjusting your input.", "recipes": [], "recipe_source": "none"}

    scored = score(filtered, context)

    health = health_score(context)
    sugg = suggestion(health)
    conds = condition_foods(context)

    result = {
        "health_score": health,
        "suggestion": sugg,
        "recipes": scored,
        "explanations": explanations,
        "condition_foods": conds,
        "recipe_source": "fallback" if is_fallback else "spoonacular"
    }

    try:
        save_history({"input": text[:200], "result": result})
    except Exception as err:
        print("save_history failed:", err)

    return result