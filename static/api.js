async function fetchRecommendations(journal) {
    const btn = document.getElementById('analyzeBtn');
    const input = document.getElementById('journalInput');
    const loading = document.getElementById('loadingState');
    const results = document.getElementById('resultsSection');

    btn.disabled = true;
    input.disabled = true;
    loading.classList.remove('hidden');
    results.classList.add('hidden');

    try {
        const res = await fetch('/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ journal })
        });

        if (!res.ok) throw new Error('Server error');

        const data = await res.json();

        // Render results
        renderResults(data);

    } catch (e) {
        console.error('API Error:', e);
        showError(e.message || 'Failed to analyze diet. Please try again.');
    } finally {
        btn.disabled = false;
        input.disabled = false;
        loading.classList.add('hidden');
    }
}

function renderResults(data) {
    const results = document.getElementById('resultsSection');
    const scoreRing = document.getElementById('scoreRing');
    const scoreValue = document.getElementById('scoreValue');
    const scoreText = document.getElementById('scoreText');
    const suggestionText = document.getElementById('suggestionText');
    const conditionFoods = document.getElementById('conditionFoods');
    const recipesGrid = document.getElementById('recipesGrid');

    // Health Score
    const score = data.health_score || 0;
    const percentage = Math.min(100, Math.max(0, score * 10)); // Assuming score 0-10
    scoreRing.style.setProperty('--percentage', percentage);
    scoreValue.textContent = score.toFixed(1);
    scoreText.textContent = getScoreText(score);

    // Suggestion
    suggestionText.textContent = data.suggestion || 'No specific suggestions available.';

    // Condition Foods
    if (data.condition_foods && Object.keys(data.condition_foods).length > 0) {
        let html = '';
        for (const [condition, foods] of Object.entries(data.condition_foods)) {
            html += `<div class="mb-4">
                <h4 class="font-display font-bold text-sm uppercase tracking-wider text-gray-500 mb-2">${condition}</h4>
                <div class="flex flex-wrap gap-2">
                    ${foods.map(food => `<span class="text-xs bg-brand-50 text-brand-700 px-2.5 py-1 rounded-full">${food}</span>`).join('')}
                </div>
            </div>`;
        }
        conditionFoods.innerHTML = html;
        document.getElementById('conditionSection').classList.remove('hidden');
    } else {
        document.getElementById('conditionSection').classList.add('hidden');
    }

    // Recipes
    if (data.recipes && data.recipes.length > 0) {
        recipesGrid.innerHTML = data.recipes.map((recipe, i) => {
            const img = recipe.image || `https://picsum.photos/seed/recipe${i}/400/300.jpg`;
            const title = recipe.title || 'Untitled Recipe';
            const explanation = data.explanations?.[recipe.id] || 'Balanced nutrition';
            const nutrients = recipe.nutrition?.nutrients || [];
            const cal = nutrients.find(n => n.name === 'Calories');
            const pro = nutrients.find(n => n.name === 'Protein');
            const carb = nutrients.find(n => n.name === 'Carbohydrates');
            const readyMin = recipe.readyInMinutes || '?';
            const servings = recipe.servings || '?';

            return `<div class="recipe-card bg-white rounded-2xl overflow-hidden border border-gray-100 shadow-sm anim-up" style="animation-delay:${i * 0.1}s;opacity:0">
                <div class="relative aspect-[4/3] overflow-hidden">
                    <img src="${img}" alt="${title}" class="r-img w-full h-full object-cover transition-transform duration-500" loading="lazy">
                    <div class="absolute top-3 left-3">
                        <span class="inline-flex items-center gap-1 bg-white/90 backdrop-blur-sm text-brand-700 text-xs font-semibold px-2.5 py-1 rounded-lg">
                            ${explanation}
                        </span>
                    </div>
                    <div class="absolute bottom-3 right-3 flex items-center gap-1 bg-black/50 backdrop-blur-sm text-white text-xs font-medium px-2.5 py-1 rounded-lg">
                        <span class="iconify" data-icon="mdi:clock-outline"></span> ${readyMin} min
                    </div>
                </div>
                <div class="p-5">
                    <h3 class="font-display font-bold text-base mb-2 line-clamp-2 leading-snug">${title}</h3>
                    <div class="flex items-center gap-2 text-xs text-gray-400 mb-4">
                        <span class="flex items-center gap-1"><span class="iconify" data-icon="mdi:account-group-outline"></span> ${servings} servings</span>
                    </div>
                    <div class="grid grid-cols-3 gap-2 mb-4">
                        ${cal ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                            <div class="text-[10px] text-gray-400 uppercase tracking-wider">Cal</div>
                            <div class="font-display font-bold text-sm text-gray-700">${Math.round(cal.amount)}</div>
                        </div>` : '<div></div>'}
                        ${pro ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                            <div class="text-[10px] text-gray-400 uppercase tracking-wider">Protein</div>
                            <div class="font-display font-bold text-sm text-brand-600">${Math.round(pro.amount)}g</div>
                        </div>` : '<div></div>'}
                        ${carb ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                            <div class="text-[10px] text-gray-400 uppercase tracking-wider">Carbs</div>
                            <div class="font-display font-bold text-sm text-gray-700">${Math.round(carb.amount)}g</div>
                        </div>` : '<div></div>'}
                    </div>
                    <a href="${recipe.sourceUrl || '#'}" target="_blank" class="w-full btn-p text-white font-semibold text-sm px-4 py-2.5 rounded-xl flex items-center justify-center gap-2 transition-all hover:scale-105">
                        View Recipe <span class="iconify text-sm" data-icon="mdi:arrow-right"></span>
                    </a>
                </div>
            </div>`;
        }).join('');
        document.getElementById('recipesSection').classList.remove('hidden');
    } else {
        document.getElementById('recipesSection').classList.add('hidden');
    }

    results.classList.remove('hidden');
    results.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function getScoreText(score) {
    if (score >= 8) return 'Excellent';
    if (score >= 6) return 'Good';
    if (score >= 4) return 'Fair';
    if (score >= 2) return 'Poor';
    return 'Needs Improvement';
}

function showError(message) {
    const errorBox = document.getElementById('errorBox');
    document.getElementById('errorText').textContent = message;
    errorBox.classList.remove('hidden');
    errorBox.scrollIntoView({ behavior: 'smooth' });
}