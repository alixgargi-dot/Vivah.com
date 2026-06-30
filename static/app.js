const form = document.getElementById('milan-form');
const resultPanel = document.getElementById('result-panel');
const gauge = document.getElementById('score-gauge');
const scoreValue = document.getElementById('score-value');
const resultDecision = document.getElementById('result-decision');
const resultNames = document.getElementById('result-names');
const resultRows = document.getElementById('result-rows');

function scoreClass(score, max) {
  const ratio = score / max;
  if (ratio >= 0.8) return 'score-good';
  if (ratio >= 0.5) return 'score-mid';
  return 'score-bad';
}

function renderRows(rows) {
  resultRows.innerHTML = rows
    .map((row) => {
      const cls = scoreClass(row.score, row.max);
      return `
        <tr>
          <td>${row.name}</td>
          <td>${row.ladka}</td>
          <td>${row.ladki}</td>
          <td>${row.max}</td>
          <td class="${cls}">${row.score}</td>
        </tr>
      `;
    })
    .join('');
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const formData = new FormData(form);
  const payload = Object.fromEntries(formData.entries());

  try {
    const response = await fetch('/api/milan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || 'किसी त्रुटि ने मिलान नहीं होने दिया।');
    }

    resultPanel.classList.remove('hidden');
    resultNames.textContent = `${data.ladka_name} · ${data.ladki_name}`;
    resultDecision.textContent = data.decision;
    scoreValue.textContent = data.total_score;
    gauge.style.setProperty('--value', Math.round((data.total_score / 36) * 360));
    renderRows(data.rows);
  } catch (error) {
    resultPanel.classList.remove('hidden');
    resultNames.textContent = 'त्रुटि';
    resultDecision.textContent = error.message;
    scoreValue.textContent = '—';
    resultRows.innerHTML = '';
  }
});
