// NutriPlus Analysis Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const journalInput = document.getElementById('journalInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const historyBtn = document.getElementById('historyBtn');
    const historySection = document.getElementById('historySection');

    // Enter key to analyze
    journalInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            analyze();
        }
    });

    // Analyze button
    analyzeBtn.addEventListener('click', analyze);

    // History toggle
    historyBtn.addEventListener('click', toggleHistory);

    // Load history on page load
    loadHistory();
});

async function analyze() {
    const journal = document.getElementById('journalInput').value.trim();
    if (!journal) {
        document.getElementById('journalInput').focus();
        return;
    }

    await fetchRecommendations(journal);
}

async function toggleHistory() {
    const historySection = document.getElementById('historySection');
    const historyBtn = document.getElementById('historyBtn');

    if (historySection.classList.contains('hidden')) {
        await loadHistory();
        historySection.classList.remove('hidden');
        historyBtn.innerHTML = '<span class="iconify" data-icon="mdi:chevron-up"></span> Hide History';
    } else {
        historySection.classList.add('hidden');
        historyBtn.innerHTML = '<span class="iconify" data-icon="mdi:history"></span> Show History';
    }
}

async function loadHistory() {
    try {
        const res = await fetch('/history');
        if (!res.ok) throw new Error('Failed to load history');

        const history = await res.json();
        const historyList = document.getElementById('historyList');

        if (history.length === 0) {
            historyList.innerHTML = '<p class="text-gray-500 text-center py-8">No analysis history yet.</p>';
            return;
        }

        historyList.innerHTML = history.map(entry => `
            <div class="bg-white rounded-xl p-4 border border-gray-100 hover:shadow-md transition-shadow">
                <div class="flex items-start justify-between mb-3">
                    <div class="flex items-center gap-2">
                        <div class="w-8 h-8 bg-brand-100 rounded-lg flex items-center justify-center">
                            <span class="iconify text-brand-600 text-sm" data-icon="mdi:brain"></span>
                        </div>
                        <div>
                            <div class="font-display font-semibold text-sm text-gray-900">Analysis</div>
                            <div class="text-xs text-gray-400">${new Date(entry.timestamp).toLocaleDateString()}</div>
                        </div>
                    </div>
                    <div class="flex items-center gap-1">
                        <span class="text-xs font-semibold text-brand-600">${entry.health_score?.toFixed(1) || 'N/A'}</span>
                        <span class="iconify text-xs text-brand-600" data-icon="mdi:star"></span>
                    </div>
                </div>
                <p class="text-sm text-gray-600 line-clamp-2 mb-3">${entry.journal}</p>
                <div class="flex items-center gap-2">
                    <button onclick="loadAnalysis('${entry._id}')" class="text-xs text-brand-600 hover:text-brand-700 font-medium flex items-center gap-1">
                        <span class="iconify" data-icon="mdi:eye"></span> View Details
                    </button>
                </div>
            </div>
        `).join('');

    } catch (e) {
        console.error('History load error:', e);
        document.getElementById('historyList').innerHTML = '<p class="text-red-500 text-center py-8">Failed to load history.</p>';
    }
}

async function loadAnalysis(id) {
    try {
        const res = await fetch(`/history/${id}`);
        if (!res.ok) throw new Error('Failed to load analysis');

        const data = await res.json();

        // Populate input
        document.getElementById('journalInput').value = data.journal;

        // Render results
        renderResults(data);

        // Scroll to results
        document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });

    } catch (e) {
        console.error('Load analysis error:', e);
        showError('Failed to load analysis details.');
    }
}