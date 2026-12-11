
const API_URL = "http://127.0.0.1:8000";

const registerForm = document.getElementById("registerForm");
const loginForm = document.getElementById("loginForm");
const switchButton = document.getElementById("switchButton");
const switchLabel = document.getElementById("switchLabel");

const message = document.getElementById("message");
const formTitle = document.getElementById("formTitle");
const formDescription = document.getElementById("formDescription");

let loginMode = false;

function showMessage(text, success = false) {
    message.textContent = text;
    message.style.color = success ? "green" : "#dc2626";
}

switchButton.addEventListener("click", () => {
    loginMode = !loginMode;

    registerForm.hidden = loginMode;
    loginForm.hidden = !loginMode;

    formTitle.textContent = loginMode
        ? "Welcome Back"
        : "Create your account";

    formDescription.textContent = loginMode
        ? "Login to your dect_logo account."
        : "Join dect_logo to protect your brand.";

    switchLabel.textContent = loginMode
        ? "Don't have an account?"
        : "Already have an account?";

    switchButton.textContent = loginMode
        ? "Register"
        : "Login";

    showMessage("");
});

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = {
        username: document.getElementById("username").value.trim(),
        email: document.getElementById("registerEmail").value.trim(),
        password: document.getElementById("registerPassword").value
    };

    try {
        const response = await fetch(`${API_URL}/auth/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Registration failed.");
        }

        showMessage("Account created! You can now log in.", true);

        registerForm.reset();
        switchButton.click();

    } catch (error) {
        showMessage(error.message);
    }
});

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const data = {
        email: document.getElementById("loginEmail").value.trim(),
        password: document.getElementById("loginPassword").value
    };

    try {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Login failed.");
        }

        // Development prototype only:
        // Production should use secure HttpOnly cookies.
        sessionStorage.setItem("access_token", result.access_token);

        window.location.href = "dashboard.html";

    } catch (error) {
        showMessage(error.message);
    }
});
