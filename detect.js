
const API_URL = "http://127.0.0.1:8000";

const token = sessionStorage.getItem("access_token");

const detectForm = document.getElementById("detectForm");
const logoFile = document.getElementById("logoFile");

const previewContainer =
    document.getElementById("previewContainer");

const previewImage =
    document.getElementById("previewImage");

const previewName =
    document.getElementById("previewName");

const detectMessage =
    document.getElementById("detectMessage");

const resultSection =
    document.getElementById("resultSection");

if (!token) {
    window.location.replace("auth.html");
}


logoFile.addEventListener("change", () => {
    const file = logoFile.files[0];

    resultSection.hidden = true;

    if (!file) {
        previewContainer.hidden = true;
        return;
    }

    const allowedTypes = [
        "image/png",
        "image/jpeg",
        "image/webp"
    ];

    if (!allowedTypes.includes(file.type)) {
        detectMessage.textContent = "Unsupported image format.";
        previewContainer.hidden = true;
        logoFile.value = "";
        return;
    }

    if (file.size > 8 * 1024 * 1024) {
        detectMessage.textContent = "Maximum image size is 8 MB.";
        previewContainer.hidden = true;
        logoFile.value = "";
        return;
    }

    previewImage.src = URL.createObjectURL(file);
    previewName.textContent = file.name;

    previewContainer.hidden = false;
    detectMessage.textContent = "";
});


function createMatchCard(match) {
    const card = document.createElement("article");
    card.className = "logo-card";

    const image = document.createElement("img");

    image.src = `${API_URL}${match.image_url}`;
    image.alt = `${match.brand_name} reference logo`;
    image.loading = "lazy";

    const title = document.createElement("h3");
    title.textContent = match.brand_name;

    const category = document.createElement("p");
    category.textContent = match.category || "Uncategorized";

    const score = document.createElement("p");
    score.textContent =
        `Visual similarity score: ${match.similarity_score}%`;

    const hash = document.createElement("p");
    hash.textContent =
        `Perceptual hash: ${match.perceptual_hash_score}%`;

    const features = document.createElement("p");
    features.textContent =
        `Feature matching: ${match.feature_match_score}%`;

    card.append(image, title, category, score, hash, features);

    return card;
}


detectForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const file = logoFile.files[0];

    if (!file) {
        detectMessage.textContent = "Please select a logo.";
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const button = document.getElementById("detectButton");

    button.disabled = true;
    button.textContent = "Analyzing...";
    detectMessage.textContent = "Comparing with reference logos...";

    resultSection.hidden = true;

    try {
        const response = await fetch(`${API_URL}/detect/`, {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            },
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Logo analysis failed.");
        }

        const summary = document.getElementById("summaryResult");
        const matchesGrid = document.getElementById("matchesGrid");

        summary.replaceChildren();
        matchesGrid.replaceChildren();

        const heading = document.createElement("h3");
        heading.textContent = result.result_status.replaceAll("_", " ");

        const method = document.createElement("p");
        method.textContent =
            `Comparison method: ${result.comparison_method}`;

        const total = document.createElement("p");
        total.textContent =
            `Reference logos checked: ${result.successful_comparisons}`;

        const best = document.createElement("p");

        best.textContent = result.best_match
            ? `Closest match: ${result.best_match.brand_name} (${result.best_match.similarity_score}%)`
            : "No comparable reference logo was found.";

        summary.append(heading, method, total, best);

        result.matches.forEach((match) => {
            matchesGrid.append(createMatchCard(match));
        });

        document.getElementById("disclaimer").textContent =
            result.disclaimer;

        resultSection.hidden = false;
        detectMessage.textContent = "Logo comparison completed.";

    } catch (error) {
        detectMessage.textContent = error.message;

    } finally {
        button.disabled = false;
        button.textContent = "Analyze Logo";
    }
});
