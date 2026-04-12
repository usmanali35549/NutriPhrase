import re

NEGATIONS = ["no", "not", "avoid", "without", "dont", "never"]
INTENT_MAP = {
    "light": ["low calorie", "healthy"],
    "dinner": ["dinner"],
    "breakfast": ["breakfast"],
    "quick": ["quick", "easy"],
    "healthy": ["healthy"],
    "snack": ["snack"]
}
GOAL_PATTERNS = {
    "muscle_gain": ["muscle gain", "gain muscle", "build muscle", "bulk", "gain"],
    "weight_loss": ["weight loss", "lose weight", "shed pounds", "slim", "diet"]
}
CONDITIONS = ["thyroid", "diabetes", "hypertension"]
STOPWORDS = set(['i', 'me', 'my', 'we', 'us', 'our', 'want', 'wants', 'need', 'needs', 'have', 'has', 'eat', 'eating', 'food', 'meal', 'to', 'and', 'or', 'the', 'a', 'an', 'in', 'on', 'for', 'with', 'that', 'this', 'it', 'of', 'at', 'from', 'as', 'be', 'is'])
PREFERENCE_TERMS = ['like', 'love', 'prefer', 'enjoy', 'favourite', 'favorite']


def _clean_word(w):
    return re.sub(r"[^a-z0-9 ]", "", w.lower()).strip()


def extract_context(text):
    """Return structured context extracted from freeform user nutrition input."""
    if not isinstance(text, str):
        raise ValueError("Input text must be a string")

    text_clean = _clean_word(text)
    tokens = [t for t in text_clean.split() if t]

    context = {
        "goal": None,
        "ingredients": [],
        "conditions": [],
        "avoid": [],
        "preferences": []
    }

    # Goals
    for goal, patterns in GOAL_PATTERNS.items():
        for pat in patterns:
            if pat in text_clean:
                context["goal"] = goal
                break
        if context["goal"]:
            break

    # Conditions
    for cond in CONDITIONS:
        if cond in text_clean:
            context["conditions"].append(cond)

    # Avoid terms (+ expand to next 2 tokens)
    avoid_terms = set()
    for idx, token in enumerate(tokens):
        if token in NEGATIONS:
            for j in range(1, 3):
                if idx + j < len(tokens):
                    candidate = tokens[idx + j]
                    if candidate not in STOPWORDS:
                        avoid_terms.add(candidate)
    # explicit negative phrase with no X
    for token in tokens:
        if token in ['no', 'without', 'avoid', 'dont', 'never']:
            pass

    # Additional set from phrases like "no sugar" or "avoid fried food"
    for idx, token in enumerate(tokens):
        if token in NEGATIONS and idx + 1 < len(tokens):
            nxt = tokens[idx + 1]
            if nxt not in STOPWORDS:
                avoid_terms.add(nxt)
            if idx + 2 < len(tokens):
                nxt2 = tokens[idx + 2]
                if nxt2 not in STOPWORDS:
                    avoid_terms.add(nxt2)

    context["avoid"] = sorted(avoid_terms)

    # Intent mapping into preferences with preserving semantic order
    pref_terms = []
    for token in tokens:
        if token in INTENT_MAP:
            for p in INTENT_MAP[token]:
                p_norm = p.lower().strip()
                if p_norm and p_norm not in pref_terms:
                    pref_terms.append(p_norm)

    # Preferences - common terms after preference verbs
    for idx, token in enumerate(tokens):
        if token in PREFERENCE_TERMS:
            for j in range(1, 3):
                if idx + j < len(tokens):
                    term = tokens[idx + j]
                    term_norm = term.lower().strip()
                    if term_norm not in STOPWORDS and term_norm not in pref_terms:
                        pref_terms.append(term_norm)

    context["preferences"] = pref_terms

    # Ingredient extraction: tokens filtered by stopwords and avoids
    ingredient_candidates = []
    for token in tokens:
        if token in STOPWORDS or token in context["avoid"]:
            continue
        if token in NEGATIONS:
            continue
        if token in PREFERENCE_TERMS:
            continue
        if token in INTENT_MAP:
            continue
        if len(token) < 3 or token.isdigit():
            continue
        ingredient_candidates.append(token)

    # Keep unique preserving order
    seen = set()
    for token in ingredient_candidates:
        if token not in seen:
            seen.add(token)
            context["ingredients"].append(token)

    context["ingredients"] = context["ingredients"][:10]

    return context