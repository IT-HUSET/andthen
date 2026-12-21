(() => {
  const suits = {
    Discovery: '✧',
    Design: '◇',
    Planning: '▱',
    Engineering: '⬡',
    Verification: '◎',
  };
  const allCards = window.skillCards;
  const first = ['clarify', 'decide', 'plan', 'exec-plan'];
  const deck = [...first.map(id => allCards.find(card => card.id === id)), ...allCards.filter(card => !first.includes(card.id))];
  const byId = new Map(deck.map(card => [card.id, card]));
  const gallery = document.querySelector('#gallery');
  const filters = document.querySelector('#filters');
  const query = document.querySelector('#query');
  const reader = document.querySelector('#reader');
  const readerInner = document.querySelector('#reader-inner');
  let category = 'All skills';
  let opener;

  function escapeText(value) {
    return value.replace(/[&<>"']/g, symbol => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[symbol]));
  }

  function displayName(id) {
    return id.split('-').map(word => ['ui', 'ux'].includes(word) ? word.toUpperCase() : word[0].toUpperCase() + word.slice(1)).join(' ');
  }

  function kind(card) {
    return '<span aria-hidden="true">' + suits[card.group] + '</span> ' + card.group + (card.preview ? ' · Preview' : '');
  }

  function plate(id) {
    const corners = ['tl', 'tr', 'bl', 'br'].map(position => '<span aria-hidden="true" class="corner ' + position + '">✧</span>').join('');
    return '<span class="plate">' + corners + window.skillArt(id) + '</span>';
  }

  function makeCard(card, featured = false) {
    const button = document.createElement('button');
    button.className = featured ? 'foil' : 'skill-card';
    button.dataset.suit = card.group;
    button.dataset.id = card.id;
    const name = displayName(card.id);
    button.setAttribute('aria-label', 'Open ' + name + ' skill card' + (card.preview ? ' (Preview)' : ''));
    button.setAttribute('aria-haspopup', 'dialog');
    button.innerHTML = featured
      ? '<span class="foil-inner"><span class="foil-name">' + name + '</span><span class="foil-art">' + window.skillArt(card.id) + '</span><span class="foil-kind">' + card.group + '</span></span>'
      : plate(card.id) + '<span class="card-info"><span class="card-kind">' + kind(card) + '</span><span class="card-name">' + name + '</span><span class="card-purpose">' + escapeText(card.purpose) + '</span></span>';
    button.addEventListener('click', () => openCard(card, button));
    return button;
  }

  function renderGallery() {
    const term = query.value.trim().toLowerCase();
    const matches = deck.filter(card => (category === 'All skills' || card.group === category)
      && [card.id, displayName(card.id), card.preview ? 'Preview' : '', card.purpose,
        ...card.modes.flatMap(mode => [mode.name, mode.output])].join(' ').toLowerCase().includes(term));
    gallery.replaceChildren(...matches.map(card => makeCard(card)));
    document.querySelector('#count').textContent = matches.length + (matches.length === 1 ? ' card' : ' cards');
    document.querySelector('#empty').hidden = matches.length !== 0;
    for (const button of filters.children) {
      button.setAttribute('aria-pressed', String(button.textContent === category));
    }
  }

  function modeSlug(mode) {
    return mode.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  }

  function cornerFiligree() {
    const drawing = '<path d="M3 52V14Q3 3 14 3h38M8 37V15q0-7 7-7h22M3 28q14-2 17-11Q27 8 37 8M9 29q2-9 10-10q-1 8-10 10ZM24 8l3 3-3 3-3-3z"/>';
    return ['nw', 'ne', 'sw', 'se'].map(corner =>
      '<svg class="filigree ' + corner + '" viewBox="0 0 56 56" aria-hidden="true">' + drawing + '</svg>').join('');
  }

  function engraving(card) {
    const rings = [40, 43, 61, 69, 72].map(r => '<circle cx="100" cy="85" r="' + r + '"/>').join('');
    const rays = Array.from({length: 40}, (_, i) =>
      '<path d="M100 9v' + (i % 5 ? 3 : 7) + '" transform="rotate(' + i * 9 + ' 100 85)"/>').join('');
    return '<div class="face-art" aria-hidden="true"><svg class="instrument" viewBox="0 0 200 170">'
      + rings + rays + '<path d="M6 85h188M100 0v170" stroke-dasharray="2 6"/></svg>'
      + window.skillArt(card.id) + '</div>';
  }

  function modePicker(card, selected) {
    if (card.modes.length === 1) return '';
    const options = card.modes.map((mode, i) => '<label><input type="radio" name="flow-mode" value="' + i + '"'
      + (mode === selected ? ' checked' : '') + '><span>' + escapeText(mode.name) + '</span></label>').join('');
    return '<fieldset class="mode-picker" aria-label="Workflow mode">' + options + '</fieldset>';
  }

  function readingNotes(mode) {
    const stages = mode.rows.flat().map(([action, role, explanation, calls = []]) => {
      const handoffs = calls.map(([agent, task]) => '<li><b>' + escapeText(agent) + '</b> · ' + escapeText(task) + '</li>').join('');
      return '<div><dt>' + escapeText(action) + '<span>' + escapeText(role) + '</span></dt><dd>' + escapeText(explanation)
        + (handoffs ? '<ul>' + handoffs + '</ul>' : '') + '</dd></div>';
    }).join('');
    return '<details class="rules"><summary>Read all steps</summary><dl>' + stages + '</dl></details>';
  }

  function drawMode(card, mode) {
    readerInner.querySelector('.card-output').textContent = mode.output;
    const actors = mode.rows.flat().flatMap(([, owner, , calls = []]) => [owner, ...calls.map(([role]) => role)]);
    const roles = [...new Set(actors.flatMap(actor => actor.toLowerCase().match(/\b(?:worker|implementer|reviewer|oracle|subagent)\b/g) || []))];
    readerInner.querySelector('.role-line').textContent = roles.length
      ? 'Subagent roles · ' + roles.map(role => role === 'subagent' ? 'Generic subagent' : displayName(role)).join(' · ')
      : 'This mode runs in the current session.';
    readerInner.querySelector('.diagram-board').innerHTML = window.workflowFigure(mode, card.id)
      + '<div id="flow-note" class="flow-note" aria-live="polite" hidden></div>';
    readerInner.querySelector('.step-notes').innerHTML = readingNotes(mode);
    currentMode = mode;
  }

  let currentCard;
  let currentMode;

  function showCard(card, mode) {
    currentCard = card;
    readerInner.dataset.suit = card.group;
    const lineage = '<span class="face-code">andthen:' + card.id + '</span>';
    readerInner.innerHTML = cornerFiligree()
      + '<div class="face-top"><div class="face-type">' + kind(card) + '</div>' + lineage + '</div>'
      + '<header class="face-head"><h2 class="reader-title" id="reader-title">' + displayName(card.id) + '</h2>' + engraving(card) + '</header>'
      + '<div class="card-paper"><section class="card-brief"><p class="face-purpose">' + escapeText(card.purpose) + '</p>'
      + '<p class="result-line"><strong>Produces</strong><span class="card-output"></span></p>'
      + (card.preview ? '<p class="preview-note">A minor release may change the name, arguments, or output, or remove the skill.</p>' : '') + '</section>'
      + '<section class="flow-section"><div class="flow-heading"><h3>Workflow</h3><span>Select a step for details</span></div>'
      + modePicker(card, mode) + '<p class="role-line"></p>'
      + (card.roleNote ? '<p class="role-note">' + escapeText(card.roleNote) + '</p>' : '')
      + '<div class="diagram-board"></div></section><div class="step-notes"></div>'
      + (card.agents ? '<details class="rules"><summary>Subagent notes</summary><p>' + escapeText(card.agents) + '</p></details>' : '')
      + '</div><div class="face-foot"><span aria-hidden="true">✦</span><a href="https://github.com/IT-HUSET/andthen/blob/main/plugin/README.md#'
      + card.id + '">Skill reference</a><span aria-hidden="true">✦</span></div>';
    drawMode(card, mode);
    if (!reader.open) reader.showModal();
    reader.scrollTop = 0;
  }

  function syncReader() {
    const [prefix, id, path] = location.hash.split('/');
    const card = prefix === '#skill' && byId.get(id);
    if (card) {
      const mode = card.modes.find(item => modeSlug(item) === path) || card.modes[0];
      showCard(card, mode);
    } else if (reader.open) {
      reader.close();
      if (opener?.isConnected) opener.focus({preventScroll: true});
      else document.querySelector('#deck-title').focus({preventScroll: true});
      opener = undefined;
    }
  }

  function openCard(card, trigger) {
    opener = trigger;
    history.pushState({skillCard: true}, '', '#skill/' + card.id);
    syncReader();
  }

  function closeCard() {
    if (history.state?.skillCard) {
      history.back();
    } else {
      history.replaceState(null, '', '#collection');
      syncReader();
    }
  }

  const nodeSelector = '.workflow-figure [data-row][data-node]';

  function hideNote(restoreFocus = false) {
    const selected = readerInner.querySelector('.workflow-node[aria-pressed="true"]');
    if (!selected) return;
    const address = '[data-row="' + selected.dataset.row + '"][data-node="' + selected.dataset.node + '"]';
    readerInner.querySelector('.workflow-figure').outerHTML = window.workflowFigure(currentMode, currentCard.id);
    readerInner.querySelector('#flow-note').hidden = true;
    if (restoreFocus) readerInner.querySelector(address).focus({preventScroll: true});
  }

  function expandRow(rowIndex, nodeIndex) {
    const note = readerInner.querySelector('#flow-note');
    const figure = readerInner.querySelector('.workflow-figure');
    const scale = figure.getBoundingClientRect().width / figure.viewBox.baseVal.width;
    const space = Math.ceil((note.offsetHeight + 14) / scale);
    figure.outerHTML = window.workflowFigure(currentMode, currentCard.id, rowIndex, space);
    const node = readerInner.querySelector('[data-row="' + rowIndex + '"][data-node="' + nodeIndex + '"]');
    const box = node.getBoundingClientRect();
    const board = readerInner.querySelector('.diagram-board').getBoundingClientRect();
    note.style.top = (box.bottom - board.top + 6) + 'px';
    note.style.setProperty('--pin', (box.left + box.width / 2 - board.left) + 'px');
    node.setAttribute('aria-pressed', 'true');
    node.focus({preventScroll: true});
  }

  function selectNode(node) {
    if (node.getAttribute('aria-pressed') === 'true') {
      hideNote(true);
      return;
    }
    const rowIndex = Number(node.dataset.row);
    const nodeIndex = Number(node.dataset.node);
    const [action, role, explanation] = currentMode.rows[rowIndex][nodeIndex];
    const note = readerInner.querySelector('#flow-note');
    note.innerHTML = '<strong>' + escapeText(action) + '</strong><span>' + escapeText(role) + '</span><p>' + escapeText(explanation) + '</p>';
    note.hidden = false;
    expandRow(rowIndex, nodeIndex);
    const rect = note.getBoundingClientRect();
    if (rect.bottom > reader.clientHeight - 8) reader.scrollBy(0, rect.bottom - reader.clientHeight + 12);
    else if (rect.top < 8) reader.scrollBy(0, rect.top - 12);
  }

  reader.addEventListener('change', event => {
    if (event.target.name !== 'flow-mode') return;
    const mode = currentCard.modes[Number(event.target.value)];
    history.replaceState(history.state, '', '#skill/' + currentCard.id + '/' + modeSlug(mode));
    drawMode(currentCard, mode);
  });
  reader.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !readerInner.querySelector('#flow-note').hidden) {
      event.preventDefault();
      hideNote(true);
      return;
    }
    const node = event.target.closest(nodeSelector);
    if (node && (event.key === 'Enter' || event.key === ' ')) {
      event.preventDefault();
      selectNode(node);
    }
  });
  reader.addEventListener('cancel', event => {
    event.preventDefault();
    if (readerInner.querySelector('.workflow-node[aria-pressed="true"]')) hideNote(true);
    else closeCard();
  });
  reader.addEventListener('click', event => {
    if (event.target === reader || event.target.closest('.close')) {
      closeCard();
      return;
    }
    const node = event.target.closest(nodeSelector);
    if (node) selectNode(node);
  });
  window.addEventListener('resize', () => {
    const node = readerInner.querySelector('.workflow-node[aria-pressed="true"]');
    if (reader.open && node) expandRow(Number(node.dataset.row), Number(node.dataset.node));
  });

  for (const name of ['All skills', ...Object.keys(suits)]) {
    const button = document.createElement('button');
    button.textContent = name;
    button.addEventListener('click', () => { category = name; renderGallery(); });
    filters.append(button);
  }
  query.addEventListener('input', renderGallery);
  document.querySelector('#reset').addEventListener('click', () => {
    category = 'All skills';
    query.value = '';
    renderGallery();
    query.focus();
  });
  document.querySelector('#draw').addEventListener('click', event => {
    openCard(deck[Math.floor(Math.random() * deck.length)], event.currentTarget);
  });
  document.querySelector('#featured').append(...['plan', 'review', 'clarify'].map(id => makeCard(byId.get(id), true)));
  window.addEventListener('hashchange', syncReader);
  renderGallery();
  syncReader();
})();
