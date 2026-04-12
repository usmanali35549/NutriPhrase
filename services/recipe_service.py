import requests
from config import API_KEY

URL = "https://api.spoonacular.com/recipes/complexSearch"

def fetch_recipes(query):
    fallback = [
        {"id": "fallback1", "title": "Veggie Stir Fry", "image": "https://via.placeholder.com/300x200?text=Veggies", "nutrition": {"nutrients": [{"name": "Calories", "amount": 250}, {"name": "Protein", "amount": 12}, {"name": "Fat", "amount": 8}]}, "readyInMinutes": 20, "servings": 2},
        {"id": "fallback2", "title": "Grilled Chicken", "image": "https://via.placeholder.com/300x200?text=Chicken", "nutrition": {"nutrients": [{"name": "Calories", "amount": 320}, {"name": "Protein", "amount": 35}, {"name": "Fat", "amount": 7}]}, "readyInMinutes": 25, "servings": 3},
        {"id": "fallback3", "title": "Quinoa Salad", "image": "https://via.placeholder.com/300x200?text=Quinoa", "nutrition": {"nutrients": [{"name": "Calories", "amount": 220}, {"name": "Protein", "amount": 8}, {"name": "Fat", "amount": 6}]}, "readyInMinutes": 15, "servings": 2},
        {"id": "fallback4", "title": "Turkey Wrap", "image": "https://via.placeholder.com/300x200?text=Turkey", "nutrition": {"nutrients": [{"name": "Calories", "amount": 310}, {"name": "Protein", "amount": 28}, {"name": "Fat", "amount": 9}]}, "readyInMinutes": 10, "servings": 1}
    ]

    try:
        params = {
            "apiKey": API_KEY,
            "query": query,
            "number": 12,
            "addRecipeInformation": True,
            "addRecipeNutrition": True,
            "fillIngredients": True
        }
        res = requests.get(URL, params=params, timeout=15)

        print("STATUS:", res.status_code)
        print("RESPONSE:", res.text[:200])

        if res.status_code == 200:
            data = res.json()
            results = data.get("results", [])
            if not results:
                print("⚠️ EMPTY RESULTS")
                return fallback
            print(f"Spoonacular returned {len(results)} results for query '{query}'")
            return results

        if res.status_code == 401:
            print("🔑 Invalid Spoonacular API key (401)")
            return fallback
        if res.status_code == 402:
            print("💸 Spoonacular quota exceeded (402)")
            return fallback

        print(f"Spoonacular API status {res.status_code}: {res.text}")
        return fallback

    except Exception as e:
        print(f"API Error: {e}")

    return fallback