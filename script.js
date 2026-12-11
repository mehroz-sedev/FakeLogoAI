
const API_URL = "http://127.0.0.1:8000";

async function checkBackend() {
    const status = document.getElementById("apiStatus");
    const dot = document.querySelector(".status-dot");

    try {
        const response = await fetch(`${API_URL}/health`);

        if (!response.ok) {
            throw new Error("Backend request failed");
        }

        const data = await response.json();

        status.textContent =
            `Backend: ${data.status} | Database: ${data.database}`;

        dot.style.background = "#16a34a";

    } catch (error) {
        status.textContent = "Backend connection failed. Start FastAPI.";

        dot.style.background = "#dc2626";

        console.error(error);
    }
}

checkBackend();
