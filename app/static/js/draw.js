const token = sessionStorage.getItem('token');
const name = sessionStorage.getItem('name');

if (!token || !name) {
    window.location.href = '/';
}

document.getElementById('greeting').textContent = `Cześć, ${name}!`;

const drawSection = document.getElementById('draw-section');
const paperSection = document.getElementById('paper-section');
const alreadyDrew = document.getElementById('already-drew');
const drawBtn = document.getElementById('draw-btn');
const bag = document.getElementById('bag');
const losuTexts = document.getElementById('losu-texts');
const drawnNameEl = document.getElementById('drawn-name');
const paper = document.getElementById('paper');
const confettiContainer = document.getElementById('confetti');

const existingDraw = sessionStorage.getItem('drawn_name');
if (existingDraw) {
    showResult(existingDraw, false);
} else {
    drawSection.hidden = false;
}

drawBtn.addEventListener('click', async () => {
    drawBtn.disabled = true;
    drawBtn.textContent = 'Losuję...';

    bag.classList.add('shaking');

    const losus = losuTexts.querySelectorAll('.losu');
    for (let i = 0; i < losus.length; i++) {
        await delay(800);
        losus[i].classList.add('visible');
    }

    let drawnName;
    try {
        const res = await fetch('/api/draw', {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` },
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || 'Błąd losowania');
        }

        const data = await res.json();
        drawnName = data.drawn_name;
        sessionStorage.setItem('drawn_name', drawnName);
    } catch (err) {
        bag.classList.remove('shaking');
        losus.forEach(l => l.classList.remove('visible'));
        drawBtn.disabled = false;
        drawBtn.textContent = 'Losuj!';
        alert(err.message);
        return;
    }

    await delay(600);
    bag.classList.remove('shaking');
    bag.classList.add('bag-done');

    await delay(400);
    drawSection.hidden = true;
    showResult(drawnName, true);
});

function showResult(drawnName, animate) {
    drawnNameEl.textContent = drawnName;
    paperSection.hidden = false;

    if (animate) {
        paper.classList.add('paper-animate');
        paper.addEventListener('animationend', () => {
            spawnConfetti();
        }, { once: true });
    } else {
        alreadyDrew.hidden = false;
        paper.classList.add('paper-visible');
        spawnConfetti();
    }
}

function spawnConfetti() {
    confettiContainer.hidden = false;
    const colors = ['#c0392b', '#27ae60', '#f1c40f', '#3498db', '#e74c3c', '#2ecc71', '#f39c12'];
    for (let i = 0; i < 60; i++) {
        const piece = document.createElement('div');
        piece.className = 'confetti-piece';
        piece.style.left = Math.random() * 100 + '%';
        piece.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
        piece.style.animationDelay = Math.random() * 2 + 's';
        piece.style.animationDuration = (2 + Math.random() * 3) + 's';
        const size = 6 + Math.random() * 8;
        piece.style.width = size + 'px';
        piece.style.height = size * (0.4 + Math.random() * 0.6) + 'px';
        confettiContainer.appendChild(piece);
    }

    setTimeout(() => {
        confettiContainer.hidden = true;
        confettiContainer.innerHTML = '';
    }, 6000);
}

function delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
