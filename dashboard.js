
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("access_token");

if (!token) {
    window.location.replace("auth.html");
}

async function loadDashboard() {
    try {
        const response = await fetch(`${API_URL}/auth/me`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!response.ok) {
            throw new Error("Your session is invalid or expired.");
        }

        const user = await response.json();

        document.getElementById("welcomeMessage").textContent =
            `Welcome, ${user.username}!`;

        document.getElementById("userEmail").textContent =
            `Email: ${user.email}`;

        document.getElementById("userId").textContent =
            `User ID: ${user.id}`;

    } catch (error) {
        sessionStorage.removeItem("access_token");
        alert(error.message);
        window.location.replace("auth.html");
    }
}

document.getElementById("logoutButton").addEventListener("click", () => {
    sessionStorage.removeItem("access_token");
    window.location.replace("auth.html");
});

if (token) {
    loadDashboard();
}
