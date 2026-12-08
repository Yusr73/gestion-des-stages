const applicationsBody = document.getElementById("applications-body");
const messageBox = document.getElementById("message");

function showMessage(text, type = "success") {
    messageBox.textContent = text;
    messageBox.className = `message ${type}`;

    window.setTimeout(() => {
        messageBox.className = "message hidden";
    }, 4000);
}

function statusClass(status) {
    const classes = {
        "Déposée": "status-deposee",
        "En cours": "status-en-cours",
        "Acceptée": "status-acceptee",
        "Refusée": "status-refusee"
    };

    return classes[status] || "";
}

function updateStatistics(applications) {
    document.getElementById("total-count").textContent = applications.length;
    document.getElementById("pending-count").textContent =
        applications.filter(item => item.statut === "En cours" || item.statut === "Déposée").length;
    document.getElementById("accepted-count").textContent =
        applications.filter(item => item.statut === "Acceptée").length;
    document.getElementById("rejected-count").textContent =
        applications.filter(item => item.statut === "Refusée").length;
}

function renderApplications(applications) {
    updateStatistics(applications);

    if (applications.length === 0) {
        applicationsBody.innerHTML =
            '<tr><td colspan="4" class="empty">Aucune candidature trouvée.</td></tr>';
        return;
    }

    applicationsBody.innerHTML = applications.map(application => {
        const canDecide = application.statut === "En cours";

        return `
            <tr>
                <td>
                    <span class="student-name">${escapeHtml(application.etudiant)}</span>
                    <span class="student-id">Candidature #${application.id}</span>
                </td>
                <td>${escapeHtml(application.offre)}</td>
                <td>
                    <span class="status ${statusClass(application.statut)}">
                        ${escapeHtml(application.statut)}
                    </span>
                </td>
                <td>
                    <div class="actions">
                        <button class="action-button consult-button"
                            data-action="consult" data-id="${application.id}">
                            Consulter
                        </button>
                        <button class="action-button accept-button"
                            data-action="accept" data-id="${application.id}"
                            ${canDecide ? "" : "disabled"}>
                            Accepter
                        </button>
                        <button class="action-button reject-button"
                            data-action="reject" data-id="${application.id}"
                            ${canDecide ? "" : "disabled"}>
                            Refuser
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join("");
}

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

async function loadApplications() {
    applicationsBody.innerHTML =
        '<tr><td colspan="4" class="loading">Chargement des candidatures...</td></tr>';

    try {
        const applications = await candidatureApi.getAll();
        renderApplications(applications);
    } catch (error) {
        if (handleAuthError(error)) return;
        applicationsBody.innerHTML =
            '<tr><td colspan="4" class="empty">Impossible de charger les candidatures.</td></tr>';
        showMessage(error.message, "error");
    }
}

// --- Authentification (US02) ---
const loginOverlay = document.getElementById("login-overlay");
const loginError = document.getElementById("login-error");

function showLogin(text = "") {
    loginError.textContent = text;
    loginError.classList.toggle("hidden", !text);
    loginOverlay.classList.remove("hidden");
}

// 401 : session expirée -> reconnexion ; 403 : compte sans droits RH
function handleAuthError(error) {
    if (error.status === 401) {
        logout();
        showLogin("Veuillez vous connecter.");
        return true;
    }
    if (error.status === 403) {
        logout();
        showLogin("Ce compte n'a pas accès à l'espace RH.");
        return true;
    }
    return false;
}

document.getElementById("login-form").addEventListener("submit", async event => {
    event.preventDefault();
    try {
        await login(
            document.getElementById("login-email").value,
            document.getElementById("login-password").value
        );
        loginOverlay.classList.add("hidden");
        document.getElementById("login-password").value = "";
        await loadApplications();
    } catch (error) {
        showLogin(error.message);
    }
});

document.getElementById("logout-button").addEventListener("click", () => {
    logout();
    showLogin();
});

async function handleAction(action, id) {
    try {
        if (action === "consult") {
            const application = await candidatureApi.getById(id);
            showMessage(
                `Candidature #${application.id} : ${application.etudiant} — ${application.statut}`
            );
        }

        if (action === "accept") {
            if (!confirm("Voulez-vous vraiment accepter cette candidature ?")) return;
            await candidatureApi.accept(id);
            showMessage("La candidature a été acceptée.");
            await loadApplications();
        }

        if (action === "reject") {
            if (!confirm("Voulez-vous vraiment refuser cette candidature ?")) return;
            await candidatureApi.reject(id);
            showMessage("La candidature a été refusée.");
            await loadApplications();
        }
    } catch (error) {
        if (handleAuthError(error)) return;
        showMessage(error.message, "error");
        await loadApplications();
    }
}

applicationsBody.addEventListener("click", event => {
    const button = event.target.closest("button[data-action]");
    if (!button || button.disabled) return;

    handleAction(button.dataset.action, Number(button.dataset.id));
});

document.getElementById("refresh-button")
    .addEventListener("click", loadApplications);

if (getToken()) {
    loadApplications();
} else {
    showLogin();
}
