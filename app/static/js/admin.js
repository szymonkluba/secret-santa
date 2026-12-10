let adminPassword = '';

const loginSection = document.getElementById('admin-login');
const dashboard = document.getElementById('admin-dashboard');
const loginForm = document.getElementById('admin-login-form');
const loginError = document.getElementById('admin-login-error');
const addForm = document.getElementById('add-form');
const addError = document.getElementById('add-error');
const participantsList = document.getElementById('participants-list');
const statusFill = document.getElementById('status-fill');
const statusText = document.getElementById('status-text');
const resetBtn = document.getElementById('reset-btn');
const logoutBtn = document.getElementById('logout-btn');
const confirmOverlay = document.getElementById('confirm-overlay');
const confirmYes = document.getElementById('confirm-yes');
const confirmNo = document.getElementById('confirm-no');
const confirmText = document.getElementById('confirm-text');

function authHeader() {
    return { 'Authorization': `Bearer ${adminPassword}` };
}

loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    loginError.hidden = true;
    adminPassword = document.getElementById('admin-password').value;

    try {
        const res = await fetch('/api/admin/status', { headers: authHeader() });
        if (!res.ok) throw new Error('Nieprawidłowe hasło');
        loginSection.hidden = true;
        dashboard.hidden = false;
        await loadDashboard();
    } catch (err) {
        loginError.textContent = err.message;
        loginError.hidden = false;
        adminPassword = '';
    }
});

logoutBtn.addEventListener('click', () => {
    adminPassword = '';
    dashboard.hidden = true;
    loginSection.hidden = false;
    document.getElementById('admin-password').value = '';
});

async function loadDashboard() {
    try {
        const res = await fetch('/api/admin/status', { headers: authHeader() });
        const data = await res.json();

        statusText.textContent = `${data.drawn_count} / ${data.total}`;
        const pct = data.total > 0 ? (data.drawn_count / data.total) * 100 : 0;
        statusFill.style.width = pct + '%';

        if (data.participants.length === 0) {
            participantsList.innerHTML = '<p class="empty-msg">Brak uczestników</p>';
        } else {
            participantsList.innerHTML = data.participants.map(p => `
                <div class="participant-row">
                    <span class="participant-status ${p.has_drawn ? 'drawn' : 'pending'}">
                        ${p.has_drawn ? '&#10003;' : '&#8226;'}
                    </span>
                    <span class="participant-name">${escapeHtml(p.name)}</span>
                    <button class="btn btn-small btn-danger" onclick="removeParticipant(${p.id})"
                            ${data.drawn_count > 0 ? 'disabled title="Najpierw zresetuj losowanie"' : ''}>
                        Usuń
                    </button>
                </div>
            `).join('');
        }
    } catch (err) {
        console.error('Błąd ładowania statusu:', err);
    }
}

addForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    addError.hidden = true;

    const name = document.getElementById('new-name').value.trim();
    const code = document.getElementById('new-code').value.trim();

    try {
        const res = await fetch('/api/admin/participants', {
            method: 'POST',
            headers: { ...authHeader(), 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, personal_code: code }),
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || 'Błąd dodawania');
        }

        document.getElementById('new-name').value = '';
        document.getElementById('new-code').value = '';
        await loadDashboard();
    } catch (err) {
        addError.textContent = err.message;
        addError.hidden = false;
    }
});

async function removeParticipant(id) {
    try {
        const res = await fetch(`/api/admin/participants/${id}`, {
            method: 'DELETE',
            headers: authHeader(),
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || 'Błąd usuwania');
        }

        await loadDashboard();
    } catch (err) {
        alert(err.message);
    }
}

resetBtn.addEventListener('click', () => {
    confirmText.textContent = 'Czy na pewno chcesz zresetować losowanie? Wszystkie wyniki zostaną usunięte.';
    confirmOverlay.hidden = false;
});

confirmYes.addEventListener('click', async () => {
    confirmOverlay.hidden = true;
    try {
        const res = await fetch('/api/admin/reset', {
            method: 'POST',
            headers: authHeader(),
        });

        if (!res.ok) throw new Error('Błąd resetowania');
        await loadDashboard();
    } catch (err) {
        alert(err.message);
    }
});

confirmNo.addEventListener('click', () => {
    confirmOverlay.hidden = true;
});

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
