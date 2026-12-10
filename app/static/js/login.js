const form = document.getElementById('login-form');
const errorEl = document.getElementById('login-error');

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errorEl.hidden = true;

    const name = document.getElementById('name').value.trim();
    const code = document.getElementById('code').value.trim();

    try {
        const res = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, personal_code: code }),
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || 'Błąd logowania');
        }

        const data = await res.json();
        sessionStorage.setItem('token', data.token);
        sessionStorage.setItem('name', data.name);
        sessionStorage.setItem('participant_id', data.participant_id);

        if (data.has_drawn && data.drawn_name) {
            sessionStorage.setItem('drawn_name', data.drawn_name);
        } else {
            sessionStorage.removeItem('drawn_name');
        }

        window.location.href = '/losowanie';
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.hidden = false;
    }
});
