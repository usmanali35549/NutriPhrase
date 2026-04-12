// Recipes Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');

    // Enter key to search
    searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            searchRecipes();
        }
    });

    // Search button
    searchBtn.addEventListener('click', searchRecipes);

    // Quick search buttons
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            quickSearch(this.textContent.trim());
        });
    });
});

function quickSearch(term) {
    document.getElementById('searchInput').value = term;
    searchRecipes();
}

async function searchRecipes() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) {
        document.getElementById('searchInput').focus();
        return;
    }

    const btn = document.getElementById('searchBtn');
    const loading = document.getElementById('loading');
    const errorBox = document.getElementById('errorBox');
    const recipeGrid = document.getElementById('recipeGrid');
    const emptyState = document.getElementById('emptyState');
    const initialState = document.getElementById('initialState');

    btn.disabled = true;
    initialState.classList.add('hidden');
    emptyState.classList.add('hidden');
    errorBox.classList.add('hidden');
    recipeGrid.innerHTML = '';
    loading.classList.remove('hidden');

    try {
        const res = await fetch('/recommend', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ journal: `I want ${query}` })
        });

        if (!res.ok) throw new Error('Server error');

        const data = await res.json();
        renderRecipes(data.recipes || [], data.explanations || {});

    } catch (e) {
        console.error('Search error:', e);
        errorBox.classList.remove('hidden');
        document.getElementById('errorText').textContent = e.message || 'Could not fetch recipes. Please try a different search term.';
    } finally {
        btn.disabled = false;
        loading.classList.add('hidden');
    }
}

function renderRecipes(recipes, explanations) {
    const grid = document.getElementById('recipeGrid');
    const emptyState = document.getElementById('emptyState');

    if (recipes.length === 0) {
        emptyState.classList.remove('hidden');
        return;
    }

    grid.innerHTML = recipes.map((r, i) => {
        const img = r.image || `https://picsum.photos/seed/recipe${i}/400/300.jpg`;
        const title = r.title || 'Untitled';
        const explanation = explanations[r.id] || 'Balanced';
        const nutrients = r.nutrition?.nutrients || [];
        const cal = nutrients.find(n => n.name === 'Calories');
        const pro = nutrients.find(n => n.name === 'Protein');
        const fat = nutrients.find(n => n.name === 'Fat');
        const readyMin = r.readyInMinutes || '?';
        const servings = r.servings || '?';
        const diets = r.diets || [];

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
                ${diets.length > 0 ? `<div class="flex flex-wrap gap-1.5 mb-3">
                    ${diets.slice(0,3).map(d => `<span class="text-[10px] font-semibold uppercase tracking-wider text-brand-600 bg-brand-50 px-2 py-0.5 rounded">${d}</span>`).join('')}
                </div>` : ''}
                <div class="flex items-center gap-2 text-xs text-gray-400 mb-4">
                    <span class="flex items-center gap-1"><span class="iconify" data-icon="mdi:account-group-outline"></span> ${servings} servings</span>
                </div>
                <div class="grid grid-cols-3 gap-2">
                    ${cal ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                        <div class="text-[10px] text-gray-400 uppercase tracking-wider">Cal</div>
                        <div class="font-display font-bold text-sm text-gray-700">${Math.round(cal.amount)}</div>
                    </div>` : '<div></div>'}
                    ${pro ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                        <div class="text-[10px] text-gray-400 uppercase tracking-wider">Protein</div>
                        <div class="font-display font-bold text-sm text-brand-600">${Math.round(pro.amount)}g</div>
                    </div>` : '<div></div>'}
                    ${fat ? `<div class="bg-gray-50 rounded-lg p-2 text-center">
                        <div class="text-[10px] text-gray-400 uppercase tracking-wider">Fat</div>
                        <div class="font-display font-bold text-sm text-gray-700">${Math.round(fat.amount)}g</div>
                    </div>` : '<div></div>'}
                </div>
            </div>
        </div>`;
    }).join('');
}