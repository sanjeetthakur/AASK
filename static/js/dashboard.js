const previousValues = {
    wallet: 0,
    currentValue: 0,
    pl: 0,
};

function numberFromCurrencyLike(value) {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : 0;
}

function formatCurrency(value) {
    return `INR ${numberFromCurrencyLike(value).toFixed(2)}`;
}

function animateCurrency(id, from, to, withSign = false) {
    const node = document.getElementById(id);
    if (!node) return;

    const start = performance.now();
    const duration = 650;

    function frame(now) {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const value = from + (to - from) * eased;
        const prefix = withSign && value > 0 ? "+" : "";
        node.textContent = `${prefix}${formatCurrency(value)}`;

        if (progress < 1) {
            requestAnimationFrame(frame);
        }
    }

    requestAnimationFrame(frame);
}

function updatePLTone(plValue) {
    const plNode = document.getElementById("kpi-pl");
    if (!plNode) return;

    plNode.classList.remove("kpi-pos", "kpi-neg", "kpi-neutral");
    if (plValue > 0) {
        plNode.classList.add("kpi-pos");
    } else if (plValue < 0) {
        plNode.classList.add("kpi-neg");
    } else {
        plNode.classList.add("kpi-neutral");
    }
}

function stampUpdateTime() {
    const node = document.getElementById("dash-updated-at");
    if (node) {
        node.textContent = `Updated ${new Date().toLocaleTimeString()}`;
    }
}

async function loadLeaderboard() {
    const list = document.getElementById("leaderboard-list");
    if (!list) return;

    const res = await fetch("/api/leaderboard/");
    if (!res.ok) return;
    const data = await res.json();

    list.innerHTML = "";
    data.forEach((row, idx) => {
        const li = document.createElement("li");
        li.textContent = `${idx + 1}. ${row.username} - ${formatCurrency(row.balance)}`;
        list.appendChild(li);
    });
}

async function loadDashboardKpis() {
    const res = await fetch("/api/portfolio/");
    if (!res.ok) return;
    const data = await res.json();

    const wallet = numberFromCurrencyLike(data.balance);
    const currentValue = numberFromCurrencyLike(data.current_value);
    const pl = numberFromCurrencyLike(data.profit_loss);

    animateCurrency("kpi-wallet", previousValues.wallet, wallet);
    animateCurrency("kpi-current-value", previousValues.currentValue, currentValue);
    animateCurrency("kpi-pl", previousValues.pl, pl, true);
    updatePLTone(pl);

    previousValues.wallet = wallet;
    previousValues.currentValue = currentValue;
    previousValues.pl = pl;
    stampUpdateTime();
}

async function refreshDashboard() {
    await Promise.allSettled([loadDashboardKpis(), loadLeaderboard()]);
}

refreshDashboard().catch(() => {});
setInterval(() => {
    refreshDashboard().catch(() => {});
}, 20000);
