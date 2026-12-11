
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("access_token");

const logoForm = document.getElementById("logoForm");
const uploadMessage = document.getElementById("uploadMessage");
const logoGrid = document.getElementById("logoGrid");
const listMessage = document.getElementById("listMessage");

if (!token) {
    window.location.replace("auth.html");
}

function authHeaders() {
    return {
        "Authorization": `Bearer ${token}`
    };
}

function showUploadMessage(message, success = false) {
    uploadMessage.textContent = message;
    uploadMessage.style.color = success ? "green" : "#dc2626";
}

async function checkAdmin() {
    try {
        const response = await fetch(`${API_URL}/auth/me`, {
            headers: authHeaders()
        });

        if (!response.ok) {
            throw new Error("Session expired. Please log in again.");
        }

        const user = await response.json();

        if (!user.is_admin) {
            document.getElementById("uploadPanel").hidden = true;
            listMessage.textContent =
                "Admin permission is required to upload or delete logos.";
        }

    } catch (error) {
        sessionStorage.removeItem("access_token");
        alert(error.message);
        window.location.replace("auth.html");
    }
}

logoForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const file = document.getElementById("logoFile").files[0];

    if (!file) {
        showUploadMessage("Please select a logo image.");
        return;
    }

    if (file.size > 8 * 1024 * 1024) {
        showUploadMessage("Image size must not exceed 8 MB.");
        return;
    }

    const formData = new FormData();

    formData.append("brand_name",
        document.getElementById("brandName").value.trim());

    formData.append("category",
        document.getElementById("category").value.trim());

    formData.append("description",
        document.getElementById("description").value.trim());

    formData.append("file", file);

    try {
        const response = await fetch(`${API_URL}/reference-logos/`, {
            method: "POST",
            headers: authHeaders(),
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Upload failed.");
        }

        showUploadMessage(result.message, true);

        logoForm.reset();

        await loadLogos();

    } catch (error) {
        showUploadMessage(error.message);
    }
});


async function loadLogos(search = "") {
    logoGrid.replaceChildren();
    listMessage.textContent = "Loading reference logos...";

    try {
        const params = new URLSearchParams({
            q: search,
            limit: "100"
        });

        const response = await fetch(
            `${API_URL}/reference-logos/?${params}`,
            {
                headers: authHeaders()
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Unable to load logos.");
        }

        document.getElementById("resultCount").textContent =
            `Found ${result.total} reference logo(s).`;

        listMessage.textContent = "";

        if (result.items.length === 0) {
            listMessage.textContent = "No reference logos found.";
            return;
        }

        result.items.forEach((logo) => {
            const card = document.createElement("article");
            card.className = "logo-card";

            const image = document.createElement("img");
            image.src = `${API_URL}${logo.image_url}`;
            image.alt = `${logo.brand_name} reference logo`;
            image.loading = "lazy";

            const title = document.createElement("h3");
            title.textContent = logo.brand_name;

            const category = document.createElement("p");
            category.textContent = logo.category || "Uncategorized";

            const description = document.createElement("p");
            description.textContent = logo.description || "";

            card.append(image, title, category, description);

            if (!document.getElementById("uploadPanel").hidden) {
                const deleteButton = document.createElement("button");
                deleteButton.textContent = "Delete";
                deleteButton.type = "button";

                deleteButton.addEventListener("click", () => {
                    deleteLogo(logo.id);
                });

                card.append(deleteButton);
            }

            logoGrid.append(card);
        });

    } catch (error) {
        listMessage.textContent = error.message;
    }
}


async function deleteLogo(id) {
    if (!confirm("Are you sure you want to delete this reference logo?")) {
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/reference-logos/${id}`,
            {
                method: "DELETE",
                headers: authHeaders()
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Delete failed.");
        }

        await loadLogos(
            document.getElementById("searchInput").value.trim()
        );

    } catch (error) {
        alert(error.message);
    }
}


document.getElementById("searchButton").addEventListener("click", () => {
    loadLogos(
        document.getElementById("searchInput").value.trim()
    );
});

document.getElementById("searchInput").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        loadLogos(event.target.value.trim());
    }
});


async function initialize() {
    await checkAdmin();
    await loadLogos();
}

if (token) {
    initialize();
}
