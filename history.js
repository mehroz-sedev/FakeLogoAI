
const API_BASE = "http://127.0.0.1:8000";
const token = sessionStorage.getItem("access_token");

const historyList = document.getElementById("historyList");
const historyMessage = document.getElementById("historyMessage");
const totalScans = document.getElementById("totalScans");
const clearHistoryBtn = document.getElementById("clearHistoryBtn");

if (!token) {
    window.location.href = "auth.html";
}

function authHeaders() {
    return {
        "Authorization": `Bearer ${token}`
    };
}

function formatDate(value) {
    if (!value) return "Date unavailable";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return "Date unavailable";
    }

    return date.toLocaleString();
}

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;

    return element;
}

function createHistoryCard(item) {
    const card = createElement("article", "history-card");

    const image = createElement("img", "history-thumbnail");
    image.alt = "Uploaded logo";

    if (item.image_url) {
        image.src = API_BASE + item.image_url;
    } else {
        image.alt = "Image unavailable";
    }

    const details = createElement("div", "history-details");

    const name = createElement(
        "h3",
        "",
        item.file_name || "Unnamed logo"
    );

    const brand = createElement(
        "p",
        "",
        `Closest brand: ${item.matched_brand || "No strong match"}`
    );

    const score = createElement(
        "p",
        "",
        `Similarity: ${
            item.similarity_score == null
                ? "N/A"
                : Number(item.similarity_score).toFixed(2) + "%"
        }`
    );

    const date = createElement(
        "p",
        "history-date",
        formatDate(item.created_at)
    );

    const status = createElement(
        "span",
        "history-status",
        (item.result_status || "unknown").replaceAll("_", " ")
    );

    const actions = createElement("div", "history-actions");

    const reportLink = createElement(
        "a",
        "primary-btn",
        "View Report"
    );
    reportLink.href = `report.html?id=${encodeURIComponent(item.id)}`;

    const deleteButton = createElement(
        "button",
        "danger-outline-btn",
        "Delete"
    );

    deleteButton.addEventListener("click", () => {
        deleteOneRecord(item.id, deleteButton);
    });

    details.append(name, brand, score, date, status, actions);
    actions.append(reportLink, deleteButton);
    card.append(image, details);

    return card;
}

async function loadHistory() {
    historyMessage.textContent = "Loading your history...";
    historyList.replaceChildren();

    try {
        const response = await fetch(`${API_BASE}/history/`, {
            headers: authHeaders()
        });

        if (response.status === 401) {
            sessionStorage.removeItem("access_token");
            window.location.href = "auth.html";
            return;
        }

        if (!response.ok) {
            throw new Error("Could not load detection history.");
        }

        const data = await response.json();
        const items = data.items || [];

        totalScans.textContent = data.total ?? items.length;

        if (items.length === 0) {
            historyMessage.textContent = "You have no detection history yet.";
            return;
        }

        historyMessage.textContent = "";

        for (const item of items) {
            historyList.appendChild(createHistoryCard(item));
        }
    } catch (error) {
        historyMessage.textContent = error.message;
    }
}

async function deleteOneRecord(id, button) {
    const confirmed = window.confirm(
        "Are you sure you want to delete this detection record?"
    );

    if (!confirmed) return;

    button.disabled = true;

    try {
        const response = await fetch(
            `${API_BASE}/history/${encodeURIComponent(id)}`,
            {
                method: "DELETE",
                headers: authHeaders()
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not delete this record.");
        }

        await loadHistory();
    } catch (error) {
        window.alert(error.message);
        button.disabled = false;
    }
}

clearHistoryBtn.addEventListener("click", async () => {
    const confirmed = window.confirm(
        "This will permanently delete all your detection history. Continue?"
    );

    if (!confirmed) return;

    clearHistoryBtn.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/history/`, {
            method: "DELETE",
            headers: authHeaders()
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not clear history.");
        }

        await loadHistory();
        historyMessage.textContent =
            `${data.deleted_count} detection record(s) deleted.`;
    } catch (error) {
        window.alert(error.message);
    } finally {
        clearHistoryBtn.disabled = false;
    }
});

document.getElementById("logoutBtn").addEventListener("click", () => {
    sessionStorage.removeItem("access_token");
    window.location.href = "auth.html";
});

if (token) {
    loadHistory();
}
