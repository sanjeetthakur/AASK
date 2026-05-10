function currency(value) {
    return `INR ${Number(value).toFixed(2)}`;
}

function numberValue(value) {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : 0;
}

const previousSummary = {
    Wallet: 0,
    Investment: 0,
    "Current Value": 0,
    "P/L": 0,
};

function animateValue(node, from, to) {
    const start = performance.now();
    const duration = 700;

    function step(now) {
        const progress = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const val = from + (to - from) * eased;
        node.textContent = currency(val);
        if (progress < 1) requestAnimationFrame(step);
    }

    requestAnimationFrame(step);
}

function summaryClass(label, value) {
    if (label !== "P/L") return "";
    if (value > 0) return "kpi-pos";
    if (value < 0) return "kpi-neg";
    return "kpi-neutral";
}

function updatePortfolioTimestamp() {
    const ts = document.getElementById("portfolio-updated-at");
    if (ts) {
        ts.textContent = `Updated ${new Date().toLocaleTimeString()}`;
    }
}

async function loadPortfolio() {
    const res = await fetch("/api/portfolio/");
    if (!res.ok) return;
    const data = await res.json();

    const summary = document.getElementById("portfolio-summary");
    summary.innerHTML = "";

    [
        ["Wallet", data.balance],
        ["Investment", data.total_investment],
        ["Current Value", data.current_value],
        ["P/L", data.profit_loss],
    ].forEach(([label, value]) => {
        const card = document.createElement("div");
        card.className = "stat kpi-card";
        const valNode = document.createElement("p");
        valNode.className = `kpi-value ${summaryClass(label, numberValue(value))}`.trim();
        valNode.textContent = currency(previousSummary[label]);

        const labelNode = document.createElement("strong");
        labelNode.textContent = label;

        card.appendChild(labelNode);
        card.appendChild(valNode);
        animateValue(valNode, previousSummary[label], numberValue(value));
        previousSummary[label] = numberValue(value);
        summary.appendChild(card);
    });

    const holdingsBody = document.getElementById("holdings-body");
    holdingsBody.innerHTML = "";
    data.holdings.forEach((h) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${h.stock_symbol}</td>
            <td>${h.quantity}</td>
            <td>${currency(h.current_price)}</td>
            <td>${currency(h.market_value)}</td>
        `;
        holdingsBody.appendChild(tr);
    });

    const txBody = document.getElementById("transactions-body");
    txBody.innerHTML = "";
    data.transaction_history.forEach((tx) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
            <td>${new Date(tx.timestamp).toLocaleString()}</td>
            <td>${tx.type}</td>
            <td>${tx.stock_symbol}</td>
            <td>${tx.quantity}</td>
            <td>${currency(tx.price)}</td>
        `;
        txBody.appendChild(tr);
    });

    updatePortfolioTimestamp();
}

loadPortfolio().catch(() => {});
setInterval(() => {
    loadPortfolio().catch(() => {});
}, 15000);
