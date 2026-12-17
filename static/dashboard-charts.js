document.addEventListener("DOMContentLoaded", () => {
    const defaultStats = {
        base: { labels: [], values: [] },
        ingredients: { labels: [], values: [] },
        taste: { labels: [], values: [] },
        alcohol: { labels: [], values: [] },
        color: { labels: [], values: [] },
    };

    const statsEl = document.getElementById("stats-data");
    let stats = defaultStats;
    if (statsEl && statsEl.textContent) {
        try {
            const parsed = JSON.parse(statsEl.textContent);
            if (parsed && typeof parsed === "object") {
                stats = {
                    base: parsed.base || defaultStats.base,
                    ingredients: parsed.ingredients || defaultStats.ingredients,
                    taste: parsed.taste || defaultStats.taste,
                    alcohol: parsed.alcohol || defaultStats.alcohol,
                    color: parsed.color || defaultStats.color,
                };
            }
        } catch (e) {
            console.error("統計データの読み込みに失敗しました:", e);
        }
    }

    const charts = {};

    function createChart(panelId, canvasId, type, seriesLabel, labels, values) {
        const ctx = document.getElementById(canvasId);
        if (!ctx || typeof Chart === "undefined") return;

        charts[panelId] = new Chart(ctx, {
            type: type,
            data: {
                labels: labels,
                datasets: [{
                    label: seriesLabel,
                    data: values,
                    borderWidth: 1,
                }],
            },
            options: {
                responsive: true,
                scales: type === "bar" ? {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0 },
                    },
                } : {},
            },
        });
    }

    createChart("panel-base", "baseChart", "bar", "カクテル数", stats.base.labels, stats.base.values);
    createChart("panel-ingredients", "ingredientChart", "bar", "使用回数", stats.ingredients.labels, stats.ingredients.values);
    createChart("panel-taste", "tasteChart", "pie", "件数", stats.taste.labels, stats.taste.values);
    createChart("panel-alcohol", "alcoholChart", "bar", "カクテル数", stats.alcohol.labels, stats.alcohol.values);
    createChart("panel-color", "colorChart", "pie", "件数", stats.color.labels, stats.color.values);

    const tabs = document.querySelectorAll(".tab-btn");
    const panels = document.querySelectorAll(".chart-panel");

    tabs.forEach((tab) => {
        tab.addEventListener("click", () => {
            tabs.forEach((t) => t.setAttribute("aria-selected", "false"));
            panels.forEach((p) => { p.hidden = true; });

            tab.setAttribute("aria-selected", "true");
            const targetId = tab.getAttribute("data-target");
            const targetPanel = document.getElementById(targetId);
            if (targetPanel) {
                targetPanel.hidden = false;
                if (charts[targetId]) {
                    charts[targetId].resize();
                    charts[targetId].update();
                }
            }
        });
    });
});