
const API_BASE = "http://127.0.0.1:8000";
const token = sessionStorage.getItem("access_token");

const reportMessage = document.getElementById("reportMessage");
const reportContent = document.getElementById("reportContent");
const deleteButton = document.getElementById("deleteReportBtn");

const params = new URLSearchParams(window.location.search);
const detectionId = params.get("id");

if (!token) {
    window.location.href = "auth.html";
}

function setText(id, value) {
    document.getElementById(id).textContent = value ?? "N/A";
}

function formatDate(value) {
    if (!value) return "N/A";

    const date = new Date(value);

    return Number.isNaN(date.getTime())
        ? "N/A"
        : date.toLocaleString();
}

async function loadReport() {
    if (!detectionId || !/^\d+$/.test(detectionId)) {
        reportMessage.textContent = "Invalid detection report ID.";
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE}/history/${encodeURIComponent(detectionId)}`,
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        if (response.status === 401) {
            sessionStorage.removeItem("access_token");
            window.location.href = "auth.html";
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Report not found.");
        }

        setText("reportFileName", data.file_name || "Unnamed logo");
        setText("reportId", data.id);
        setText(
            "reportScore",
            data.similarity_score == null
                ? "N/A"
                : Number(data.similarity_score).toFixed(2) + "%"
        );
        setText("reportBrand", data.matched_brand || "No strong match");
        setText(
            "reportStatus",
            (data.result_status || "unknown").replaceAll("_", " ")
        );
        setText("reportDate", formatDate(data.created_at));
        setText(
            "reportText",
            data.report || "No additional report information."
        );

        const reportImage = document.getElementById("reportImage");

        if (data.image_url) {
            reportImage.src = API_BASE + data.image_url;
        } else {
            reportImage.alt = "Uploaded image is unavailable.";
        }

        reportMessage.textContent = "";
        reportContent.hidden = false;
    } catch (error) {
        reportMessage.textContent = error.message;
    }
}

deleteButton.addEventListener("click", async () => {
    const confirmed = window.confirm(
        "Permanently delete this detection report?"
    );

    if (!confirmed) return;

    deleteButton.disabled = true;

    try {
        const response = await fetch(
            `${API_BASE}/history/${encodeURIComponent(detectionId)}`,
            {
                method: "DELETE",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Could not delete report.");
        }

        window.location.href = "history.html";
    } catch (error) {
        window.alert(error.message);
        deleteButton.disabled = false;
    }
});

document.getElementById("logoutBtn").addEventListener("click", () => {
    sessionStorage.removeItem("access_token");
    window.location.href = "auth.html";
});

if (token) {
    loadReport();
}
