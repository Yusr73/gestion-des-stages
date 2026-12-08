const API_BASE_URL = "http://127.0.0.1:8000";

function getToken() {
    return localStorage.getItem("token");
}

async function apiRequest(endpoint, options = {}) {
    const token = getToken();
    const isFormData = options.body instanceof FormData;

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers: {
            // Pour un envoi de fichiers, le navigateur fixe lui-même le Content-Type (boundary)
            ...(isFormData ? {} : { "Content-Type": "application/json" }),
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
            ...options.headers
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        const error = new Error(
            typeof data.detail === "string" ? data.detail : "Une erreur est survenue."
        );
        error.status = response.status;
        throw error;
    }

    return data;
}

async function login(email, password) {
    const data = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password })
    });
    localStorage.setItem("token", data.access_token);
    return data;
}

function register(email, password) {
    return apiRequest("/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, password })
    });
}

function logout() {
    localStorage.removeItem("token");
}

const offreApi = {
    getAll: () => apiRequest("/offres")
};

const candidatureApi = {
    // Espace RH
    getAll: () => apiRequest("/candidatures"),
    getById: (id) => apiRequest(`/candidatures/${id}`),
    accept: (id) => apiRequest(`/candidatures/${id}/accepter`, {
        method: "POST"
    }),
    reject: (id) => apiRequest(`/candidatures/${id}/refuser`, {
        method: "POST"
    }),
    // Espace étudiant
    mine: () => apiRequest("/candidatures/me"),
    apply: (offreId, cv, lettre) => {
        const form = new FormData();
        form.append("offre_id", offreId);
        form.append("cv", cv);
        form.append("lettre", lettre);
        return apiRequest("/candidatures", { method: "POST", body: form });
    }
};
