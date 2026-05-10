let currentSymbol = "";
let lineChart = null;
let candleChart = null;

function setTradeResult(message, isError = false) {
    const node = document.getElementById("trade-result");
    node.textContent = message;
    node.classList.remove("ok", "err");
    node.classList.add(isError ? "err" : "ok");
}

function setTradeButtonsDisabled(disabled) {
    document.getElementById("buy-btn").disabled = disabled;
    document.getElementById("sell-btn").disabled = disabled;
}

function clearCharts() {
    if (lineChart) {
        lineChart.destroy();
        lineChart = null;
    }
    if (candleChart) {
        candleChart.destroy();
        candleChart = null;
    }
}

async function parseApiResponse(res) {
    const contentType = res.headers.get("content-type") || "";
    if (contentType.includes("application/json")) {
        return res.json();
    }
    const text = await res.text();
    if (text.includes("<!DOCTYPE html") || text.includes("<html")) {
        return { detail: "Session expired. Please login again and retry." };
    }
    return { detail: text || "Unexpected server response." };
}

function getCsrfToken() {
    const cookie = document.cookie
        .split(";")
        .map((v) => v.trim())
        .find((v) => v.startsWith("csrftoken="));
    return cookie ? cookie.split("=")[1] : "";
}

function renderLineChart(points) {
    const ctx = document.getElementById("line-chart").getContext("2d");
    if (lineChart) lineChart.destroy();
    lineChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: points.map((p) => p.date),
            datasets: [{
                label: "Close",
                data: points.map((p) => p.close),
                borderColor: "#0f766e",
                tension: 0.25,
            }],
        },
    });
}

function renderCandlestickLike(points) {
    const ctx = document.getElementById("candlestick-chart").getContext("2d");
    if (candleChart) candleChart.destroy();

    const validPoints = points.filter((p) =>
        Number.isFinite(Number(p.o))
        && Number.isFinite(Number(p.h))
        && Number.isFinite(Number(p.l))
        && Number.isFinite(Number(p.c))
    );
    const labels = validPoints.map((p) => p.x);

    candleChart = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "Open",
                    data: validPoints.map((p) => Number(p.o)),
                    borderColor: "#60a5fa",
                    pointRadius: 0,
                    borderWidth: 1.6,
                    tension: 0.2,
                },
                {
                    label: "High",
                    data: validPoints.map((p) => Number(p.h)),
                    borderColor: "#22d3ee",
                    pointRadius: 0,
                    borderWidth: 1.6,
                    tension: 0.2,
                },
                {
                    label: "Low",
                    data: validPoints.map((p) => Number(p.l)),
                    borderColor: "#f59e0b",
                    pointRadius: 0,
                    borderWidth: 1.6,
                    tension: 0.2,
                },
                {
                    label: "Close",
                    data: validPoints.map((p) => Number(p.c)),
                    borderColor: "#22c55e",
                    pointRadius: 0,
                    borderWidth: 2,
                    tension: 0.2,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    ticks: { color: "#9ec5d8", maxTicksLimit: 8 },
                    grid: { color: "rgba(143, 179, 199, 0.15)" },
                },
                y: {
                    ticks: { color: "#9ec5d8" },
                    grid: { color: "rgba(143, 179, 199, 0.15)" },
                },
            },
        },
    });
}

async function fetchAI(symbol) {
    const aiNode = document.getElementById("ai-insight");
    aiNode.textContent = "Analyzing trend...";
    const res = await fetch(`/api/ai-analysis/${symbol}/`, {
        headers: { "Accept": "application/json" },
    });
    const data = await parseApiResponse(res);
    if (!res.ok) {
        aiNode.textContent = data.detail || "Unable to fetch AI analysis.";
        return;
    }
    aiNode.textContent = `${data.insight} (${data.disclaimer})`;
}

async function fetchStock(symbol) {
    setTradeButtonsDisabled(true);
    setTradeResult("Fetching market data...");
    const res = await fetch(`/api/stocks/${symbol}/`, {
        headers: { "Accept": "application/json" },
    });
    const data = await parseApiResponse(res);
    if (!res.ok) {
        setTradeButtonsDisabled(false);
        clearCharts();
        currentSymbol = "";
        document.getElementById("stock-price").textContent = "";
        throw new Error(data.detail || "Stock fetch failed");
    }

    currentSymbol = data.symbol;
    document.getElementById("stock-price").textContent = `Current Price: INR ${data.current_price}`;
    renderLineChart(data.line_chart);
    renderCandlestickLike(data.candlestick);
    try {
        await fetchAI(currentSymbol);
    } catch (error) {
        document.getElementById("ai-insight").textContent = "AI analysis temporarily unavailable.";
    }
    setTradeButtonsDisabled(false);
    setTradeResult(`Ready to trade ${currentSymbol}.`);
}

async function submitTrade(action) {
    if (!currentSymbol) {
        setTradeResult("Search a symbol first.", true);
        return;
    }
    const qty = Number(document.getElementById("trade-qty").value);
    if (!Number.isFinite(qty) || qty < 1) {
        setTradeResult("Quantity should be at least 1.", true);
        return;
    }

    setTradeButtonsDisabled(true);
    setTradeResult(`Submitting ${action.toUpperCase()} order...`);
    const res = await fetch(`/api/${action}/`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": getCsrfToken(),
        },
        body: JSON.stringify({ stock_symbol: currentSymbol, quantity: qty }),
    });
    const data = await parseApiResponse(res);
    setTradeButtonsDisabled(false);
    if (res.ok) {
        setTradeResult(data.message || "Trade completed.");
    } else {
        setTradeResult(data.detail || "Trade failed", true);
    }
}

document.getElementById("stock-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const symbol = document.getElementById("symbol").value.trim();
    if (!symbol) {
        setTradeResult("Please enter a stock symbol.", true);
        return;
    }
    try {
        await fetchStock(symbol);
    } catch (error) {
        setTradeResult(error.message, true);
    }
});

document.getElementById("buy-btn").addEventListener("click", () => submitTrade("buy"));
document.getElementById("sell-btn").addEventListener("click", () => submitTrade("sell"));
setTradeButtonsDisabled(false);
