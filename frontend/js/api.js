const API_BASE_URL = "http://127.0.0.1:8000";

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(data.detail || "Une erreur est survenue.");
    }

    return data;
}

const candidatureApi = {
    getAll: () => apiRequest("/candidatures"),
    getById: (id) => apiRequest(`/candidatures/${id}`),
    accept: (id) => apiRequest(`/candidatures/${id}/accepter`, {
        method: "POST"
    }),
    reject: (id) => apiRequest(`/candidatures/${id}/refuser`, {
        method: "POST"
    })
};
