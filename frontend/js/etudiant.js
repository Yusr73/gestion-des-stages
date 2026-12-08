const offresBody = document.getElementById("offres-body");
const candidaturesBody = document.getElementById("candidatures-body");
const messageBox = document.getElementById("message");
const loginOverlay = document.getElementById("login-overlay");
const applyOverlay = document.getElementById("apply-overlay");

let offresCache = [];
let offreEnCours = null;

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;"
    })[character]);
}

function showMessage(text, type = "success") {
    messageBox.textContent = text;
    messageBox.className = `message ${type}`;
    window.setTimeout(() => { messageBox.className = "message hidden"; }, 5000);
}

function showError(box, text) {
    box.textContent = text;
    box.classList.toggle("hidden", !text);
}

function statusClass(status) {
    return {
        "Déposée": "status-deposee",
        "En cours": "status-en-cours",
        "Acceptée": "status-acceptee",
        "Refusée": "status-refusee"
    }[status] || "";
}

function formatDate(isoDate) {
    const [y, m, d] = isoDate.split("-");
    return `${d}/${m}/${y}`;
}

// ---------------- Authentification ----------------
function showLogin(text = "") {
    showError(document.getElementById("login-error"), text);
    loginOverlay.classList.remove("hidden");
}

// 401 : session expirée ; 403 : compte sans droits étudiant (ex. compte RH)
function handleAuthError(error) {
    if (error.status === 401) {
        logout();
        showLogin("Veuillez vous connecter.");
        return true;
    }
    if (error.status === 403) {
        logout();
        showLogin("Ce compte n'a pas accès à l'espace étudiant.");
        return true;
    }
    return false;
}

async function connecter(email, password) {
    await login(email, password);
    loginOverlay.classList.add("hidden");
    document.getElementById("login-password").value = "";
    document.getElementById("user-label").textContent = email;
    await chargerTout();
}

document.getElementById("login-form").addEventListener("submit", async event => {
    event.preventDefault();
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;
    try {
        await connecter(email, password);
    } catch (error) {
        showLogin(error.message);
    }
});

document.getElementById("register-button").addEventListener("click", async () => {
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;
    if (!email || password.length < 6) {
        showLogin("Renseignez un e-mail et un mot de passe de 6 caractères minimum.");
        return;
    }
    try {
        await register(email, password);
        await connecter(email, password);
        showMessage("Compte créé, bienvenue !");
    } catch (error) {
        showLogin(error.message);
    }
});

document.getElementById("logout-button").addEventListener("click", () => {
    logout();
    offresBody.innerHTML = "";
    candidaturesBody.innerHTML = "";
    showLogin();
});

// ---------------- Offres (US04) ----------------
function renderOffres() {
    if (offresCache.length === 0) {
        offresBody.innerHTML =
            '<tr><td colspan="4" class="empty">Aucune offre ouverte pour le moment.</td></tr>';
        return;
    }

    offresBody.innerHTML = offresCache.map(offre => {
        const dejaPostule = offre.dejaPostule;
        return `
            <tr>
                <td>
                    <span class="student-name">${escapeHtml(offre.titre)}</span>
                    <span class="student-id">${escapeHtml(offre.description)}</span>
                </td>
                <td>${escapeHtml(offre.entreprise)}</td>
                <td>${formatDate(offre.date_limite)}</td>
                <td>
                    <button class="action-button accept-button"
                        data-offre="${offre.id}" ${dejaPostule ? "disabled" : ""}>
                        ${dejaPostule ? "Déjà postulé" : "Postuler"}
                    </button>
                </td>
            </tr>`;
    }).join("");
}

// ---------------- Mes candidatures (US10) ----------------
function renderCandidatures(candidatures) {
    if (candidatures.length === 0) {
        candidaturesBody.innerHTML =
            '<tr><td colspan="3" class="empty">Vous n\'avez pas encore postulé.</td></tr>';
        return;
    }

    candidaturesBody.innerHTML = candidatures.map(c => `
        <tr>
            <td>#${c.id}</td>
            <td>${escapeHtml(c.offre)}</td>
            <td>
                <span class="status ${statusClass(c.statut)}">${escapeHtml(c.statut)}</span>
            </td>
        </tr>`).join("");
}

async function chargerTout() {
    try {
        const [offres, candidatures] = await Promise.all([offreApi.getAll(), candidatureApi.mine()]);
        const dejaPostule = new Set(candidatures.map(c => c.offre_id));
        offresCache = offres.map(o => ({ ...o, dejaPostule: dejaPostule.has(o.id) }));
        renderOffres();
        renderCandidatures(candidatures);
    } catch (error) {
        if (handleAuthError(error)) return;
        showMessage(error.message, "error");
    }
}

document.getElementById("refresh-offres").addEventListener("click", chargerTout);
document.getElementById("refresh-candidatures").addEventListener("click", chargerTout);

// ---------------- Dépôt d'une candidature (US05) ----------------
offresBody.addEventListener("click", event => {
    const button = event.target.closest("button[data-offre]");
    if (!button || button.disabled) return;

    offreEnCours = offresCache.find(o => o.id === Number(button.dataset.offre));
    document.getElementById("apply-offre-titre").textContent =
        `${offreEnCours.titre} — ${offreEnCours.entreprise}`;
    document.getElementById("apply-form").reset();
    showError(document.getElementById("apply-error"), "");
    applyOverlay.classList.remove("hidden");
});

document.getElementById("apply-cancel").addEventListener("click", () => {
    applyOverlay.classList.add("hidden");
});

document.getElementById("apply-form").addEventListener("submit", async event => {
    event.preventDefault();
    const submit = document.getElementById("apply-submit");
    const errorBox = document.getElementById("apply-error");
    const cv = document.getElementById("apply-cv").files[0];
    const lettre = document.getElementById("apply-lettre").files[0];

    submit.disabled = true;
    try {
        await candidatureApi.apply(offreEnCours.id, cv, lettre);
        applyOverlay.classList.add("hidden");
        showMessage("Votre candidature a bien été déposée.");
        await chargerTout();
    } catch (error) {
        if (error.status === 401 || error.status === 403) {
            applyOverlay.classList.add("hidden");
            handleAuthError(error);
        } else {
            showError(errorBox, error.message);
        }
    } finally {
        submit.disabled = false;
    }
});

// ---------------- Démarrage ----------------
if (getToken()) {
    document.getElementById("user-label").textContent = "Mon compte";
    chargerTout();
} else {
    showLogin();
}
