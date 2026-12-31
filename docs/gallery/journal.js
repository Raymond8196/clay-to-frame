for (const section of document.querySelectorAll('section')) {
  const picks = [...section.querySelectorAll('.pick')];
  if (picks.length === 1) {
    picks[0].onclick = () => location.href = picks[0].querySelector('img').src;
    continue;
  }
  section.querySelector('h2').after(document.querySelector('#player').content.cloneNode(true));
  const find = selector => section.querySelector(selector);
  const stage = find('.stage'), slider = find('input'), reference = find('select'), play = find('.play');
  const replay = play.textContent;
  const label = n => picks[n].querySelector('strong').textContent;
  let timer, index;
  function display(n, target) {
    const image = picks[n].querySelector('img');
    target.src = image.src;
    target.alt = image.alt;
  }
  function split(value) {
    slider.value = value;
    stage.style.setProperty('--split', value + '%');
    find('.line').hidden = value === 0 || value === 100;
  }
  function show(n) {
    index = n;
    display(n, find('.current'));
    find('output').textContent = find('output').dataset.label + ' ' + label(n);
    picks.forEach((button, i) => button.setAttribute('aria-pressed', i === n));
  }
  function stop() {
    clearInterval(timer);
    timer = null;
    play.textContent = replay;
  }
  picks.forEach((button, n) => {
    reference.add(new Option(label(n), n));
    button.onclick = () => {stop(); show(n); split(0)};
  });
  reference.onchange = () => {stop(); display(reference.selectedIndex, find('.before')); split(45)};
  slider.oninput = () => {stop(); split(+slider.value)};
  play.onclick = () => {
    if (timer) return stop();
    play.textContent = play.dataset.pause;
    split(0);
    show(0);
    timer = setInterval(() => {
      show(index + 1);
      if (index === picks.length - 1) stop();
    }, 1900);
  };
  show(picks.length - 1);
  reference.onchange();
}
