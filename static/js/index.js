const form = document.getElementById('analyzeForm');
const fileInput = document.getElementById('fileInput');
const statusEl = document.getElementById('analyzeStatus');
const resultEl = document.getElementById('analyzeResult');

if (form) {
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!fileInput.files || fileInput.files.length === 0) {
      statusEl.textContent = 'Выберите файл изображения.';
      return;
    }
    statusEl.textContent = 'Анализ...';
    resultEl.textContent = '';
    try {
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);
      const resp = await fetch('/meals', { method: 'POST', body: fd });
      const data = await resp.json();
      if (!data.ok) {
        statusEl.textContent = `Ошибка: ${data.error?.message || 'unknown'}`;
        return;
      }
      statusEl.textContent = 'Готово';
      const r = data.data;
      resultEl.innerHTML = `
        <div><strong>Блюдо:</strong> ${r.name}</div>
        <div><strong>Масса:</strong> ${r.mass_grams} г</div>
        <div><strong>Калории:</strong> ${r.calories} ккал</div>
        <div><strong>Доверие:</strong> ${r.confidence != null ? Math.round(r.confidence * 100) + '%' : '—'}</div>
      `;
      await refreshMeals();
    } catch (err) {
      statusEl.textContent = `Ошибка сети: ${String(err)}`;
    }
  });
}

async function refreshMeals() {
  try {
    const resp = await fetch('/meals');
    const data = await resp.json();
    if (!data.ok) return;
    const { items, totalCalories, count } = data.data;
    const summaryEl = document.getElementById('summary');
    const mealsEl = document.getElementById('meals');
    if (summaryEl) {
      summaryEl.innerHTML = `<div><strong>Сумма калорий:</strong> ${totalCalories}</div><div><strong>Приёмов пищи:</strong> ${count}</div>`;
    }
    if (mealsEl) {
      mealsEl.innerHTML = items.map((m) => (
        `<div>${m.taken_at} — ${m.name} (${m.mass_grams} г, ${m.calories} ккал)</div>`
      )).join('');
    }
  } catch (e) {
    // без шумных ошибок на UI
  }
}

// Автоподгрузка дневника при открытии страницы
refreshMeals();



