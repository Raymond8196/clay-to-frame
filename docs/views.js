// SPDX-License-Identifier: GPL-3.0-or-later
// The individual links also work offline without JavaScript.
const mainShot = document.querySelector('.main-shot');
const choices = document.querySelectorAll('.strip a');
for (const choice of choices) {
  choice.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const img = mainShot.querySelector('img');
    mainShot.href = img.src = choice.href;
    img.alt = 'RF-35 · ' + choice.textContent.trim();
    for (const item of choices) item.setAttribute('aria-current', String(item === choice));
  });
}
