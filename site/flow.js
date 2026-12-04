(() => {
  const width = 420;
  const rowGap = 26;
  const forkGap = 49;
  const singleWidth = 222;
  const splitWidth = 174;
  const splitInset = 28;
  const handoffInset = 26;
  const handoffRight = 9;
  const handoffGap = 5;
  const handoffLineHeight = 17;
  const handoffFontSize = 15;
  const handoffFont = 'system-ui, sans-serif';
  let textMeasure;
  const styles = `
    .workflow-figure { display: block; width: 100%; height: auto; }
    .workflow-figure text { font-family: var(--sans, system-ui, sans-serif); }
    .workflow-figure .workflow-link,
    .workflow-figure .workflow-loop { fill: none; stroke: #776d5d; stroke-width: 1.45; stroke-linecap: round; stroke-linejoin: round; }
    .workflow-figure .workflow-loop { stroke-dasharray: 4 4; }
    .workflow-figure .workflow-caption { fill: #594f41; font-size: 15px; font-weight: 580; }
    .workflow-figure .workflow-node { cursor: pointer; outline: none; }
    .workflow-figure .workflow-box { fill: #fffaf0; stroke: #aa9d85; stroke-width: 1.15; }
    .workflow-figure .optional .workflow-box { stroke-dasharray: 4 3; }
    .workflow-figure .workflow-node:hover .workflow-box { stroke: var(--plate, #624333); stroke-width: 2; }
    .workflow-figure .workflow-node[aria-pressed="true"] .workflow-box {
      fill: #f0e5cf; stroke: var(--plate, #624333); stroke-width: 2;
    }
    .workflow-figure .workflow-node:focus-visible .workflow-box {
      stroke: var(--plate, #624333); stroke-width: 3; stroke-dasharray: 4 3;
    }
    .workflow-figure .workflow-action { fill: #312a21; font-size: 18px; font-weight: 680; }
    .workflow-figure .workflow-role { fill: currentColor; font-size: 15px; font-weight: 580; }
    .workflow-figure .workflow-glyph { fill: currentColor; }
    .workflow-figure .workflow-actor { color: #585041; }
    .workflow-figure .workflow-actor[data-actor="human"] { color: #854022; }
    .workflow-figure .workflow-actor[data-actor="subagent"] { color: #3b5848; }
    .workflow-figure .handoff-box { fill: #e8eee1; stroke: #b7c5ad; }
    .workflow-figure .handoff-link { fill: none; stroke: #648066; stroke-width: 1.25; stroke-linecap: round; stroke-linejoin: round; }
    .workflow-figure .handoff-role,
    .workflow-figure .handoff-task { font: ${handoffFontSize}px ${handoffFont}; }
    .workflow-figure .handoff-role { fill: #264b37; font-weight: 720; }
    .workflow-figure .handoff-task { fill: #303e2e; }
  `;

  function escapeText(text) {
    return text.replace(/[&<>"']/g, symbol => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[symbol]);
  }

  function actionLines(label, split) {
    const limit = split ? 16 : 21;
    if (label.length <= limit) return [label];
    const words = label.split(' ');
    const midway = Math.ceil(label.length / 2);
    let pivot = 1;
    while (pivot < words.length - 1 && words.slice(0, pivot).join(' ').length < midway - 3) {
      pivot++;
    }
    return [words.slice(0, pivot).join(' '), words.slice(pivot).join(' ')].filter(Boolean);
  }

  function wrapHandoffText(text, available, weight) {
    textMeasure ??= document.createElement('canvas').getContext('2d');
    textMeasure.font = `${weight} ${handoffFontSize}px ${handoffFont}`;
    const lines = [];
    for (const word of text.split(/\s+/)) {
      const last = lines.at(-1);
      if (last && textMeasure.measureText(last + ' ' + word).width <= available) {
        lines[lines.length - 1] = last + ' ' + word;
      } else {
        lines.push(word);
      }
    }
    return lines;
  }

  function layoutHandoffs(calls, nodeWidth) {
    let offset = 0;
    const available = nodeWidth - handoffInset - handoffRight - 16;
    return calls.map(([role, task]) => {
      const roleLines = wrapHandoffText(role, available, 720);
      const taskLines = wrapHandoffText(task, available, 400);
      const height = 11 + (roleLines.length + taskLines.length) * handoffLineHeight;
      const item = { role, task, roleLines, taskLines, offset, height };
      offset += height + handoffGap;
      return item;
    });
  }

  function layoutRows(mode, expandedRow, noteSpace) {
    let y = 12;
    return mode.rows.map((row, i) => {
      if (i > 0) y += mode.forks?.[i] ? forkGap : rowGap;
      const split = row.length === 2;
      const nodeWidth = split ? splitWidth : singleWidth;
      const nodes = row.map(([label, role, , calls = []], index) => {
        const x = split ? (index === 0 ? splitInset : width - splitWidth - splitInset) : (width - singleWidth) / 2;
        const handoffs = layoutHandoffs(calls, nodeWidth);
        const last = handoffs.at(-1);
        const handoffHeight = last ? last.offset + last.height + 8 : 0;
        return { x, center: x + nodeWidth / 2, label, role, lines: actionLines(label, split), handoffs, handoffHeight };
      });
      const lineCount = Math.max(...nodes.map(node => node.lines.length));
      const headerHeight = 55 + (lineCount - 1) * 19;
      const height = headerHeight + Math.max(...nodes.map(node => node.handoffHeight));
      const extra = i === expandedRow ? noteSpace : 0;
      const result = { top: y, bottom: y + height, height, headerHeight, nodeWidth, nodes, extra };
      y += height + extra;
      return result;
    });
  }

  function arrowDown(x, y) {
    return `<path class="workflow-link" d="M${x - 4.5} ${y - 5} L${x} ${y} L${x + 4.5} ${y - 5}"/>`;
  }

  function connect(previous, current, caption) {
    const start = previous.bottom + previous.extra + 2;
    const end = current.top - 2;
    const mid = caption ? start + 30 : (start + end) / 2;
    const from = previous.nodes.map(node => node.center);
    const to = current.nodes.map(node => node.center);
    let route;
    if (from.length === to.length) {
      route = to.map(x => `M${x} ${start} V${end}`).join(' ');
    } else {
      const pair = from.length === 2 ? from : to;
      route = `M${pair[0]} ${mid} H${pair[1]} `
        + from.map(x => caption && from.length === 1
          ? `M${x} ${start} V${start + 5} M${x} ${start + 23} V${mid}`
          : `M${x} ${start} V${mid}`).join(' ') + ' '
        + to.map(x => `M${x} ${mid} V${end}`).join(' ');
    }
    const label = caption
      ? `<text class="workflow-caption" x="${width / 2}" y="${start + 18}" text-anchor="middle">${escapeText(caption)}</text>`
      : '';
    const extension = previous.extra ? from.map(x => `M${x} ${previous.bottom + 2} V${start}`).join(' ') : '';
    return `<path class="workflow-link" d="${extension} ${route}"/>${to.map(x => arrowDown(x, end)).join('')}${label}`;
  }

  function loopPath(startRow, endRow, caption) {
    const left = startRow.nodes[0].x - 2;
    const start = endRow.top + endRow.height / 2;
    const end = startRow.top + startRow.height / 2;
    const gutter = 18;
    const captionY = (start + end) / 2;
    return `<path class="workflow-loop" d="M${left} ${start} H${gutter} V${end} H${left}"/>
      <path class="workflow-link" d="M${left - 5} ${end - 4.5} L${left} ${end} L${left - 5} ${end + 4.5}"/>
      <text class="workflow-caption" x="9" y="${captionY}" text-anchor="middle" dominant-baseline="central" transform="rotate(-90 9 ${captionY})">${escapeText(caption)}</text>`;
  }

  function actorGlyph(role) {
    if (/\byou\b/i.test(role)) {
      return ['human', '<path d="M0 -5.3 5.3 0 0 5.3 -5.3 0Z"/>'];
    }
    if (/implementer|reviewer|worker|oracle|subagent/i.test(role)) {
      return ['subagent', '<path d="M-5 0 -2.5 -4.4 2.5 -4.4 5 0 2.5 4.4 -2.5 4.4Z"/>'];
    }
    return ['session', '<circle r="4.3"/>'];
  }

  function bypass(row) {
    const center = width / 2;
    const right = center + row.nodeWidth / 2 + 19;
    const bottom = row.bottom + 5;
    return `<path class="workflow-loop" d="M${center} ${row.top - 8} H${right} V${bottom} H${center}"/>
      <path class="workflow-link" d="m${center + 5} ${bottom - 3.5} -5 3.5 5 3.5"/>`;
  }

  function handoffText(lines, x, y, className) {
    const spans = lines.map((line, i) =>
      `<tspan x="${x}" y="${y + i * handoffLineHeight}">${escapeText(line)}</tspan>`).join('');
    return `<text class="${className}">${spans}</text>`;
  }

  function drawHandoffs(node, row, roleY) {
    if (!node.handoffs.length) return '';
    const left = node.x + handoffInset;
    const top = row.top + row.headerHeight - 1;
    const spine = node.x + 17;
    const last = node.handoffs.at(-1);
    const links = node.handoffs.map(({offset}) => {
      const y = top + offset + 13;
      return `M${spine} ${y} H${left} m-3 -3 l3 3 -3 3`;
    }).join(' ');
    const boxes = node.handoffs.map(({offset, height, roleLines, taskLines}) => {
      const y = top + offset;
      return `<rect class="handoff-box" x="${left}" y="${y}" width="${row.nodeWidth - handoffInset - handoffRight}" height="${height}" rx="4"/>
        ${handoffText(roleLines, left + 8, y + 18, 'handoff-role')}
        ${handoffText(taskLines, left + 8, y + 18 + roleLines.length * handoffLineHeight, 'handoff-task')}`;
    }).join('');
    return `<g aria-hidden="true">${boxes}
      <path class="handoff-link" d="M${spine} ${roleY + 3} V${top + last.offset + 13} ${links}"/>
    </g>`;
  }

  function drawNode(node, row, rowIndex, nodeIndex, optional) {
    const { x, label, role, lines } = node;
    const [actorType, glyph] = actorGlyph(role);
    const textX = x + 12;
    const title = lines.map((line, i) => `<tspan x="${textX}" dy="${i ? 19 : 0}">${escapeText(line)}</tspan>`).join('');
    const roleY = row.top + row.headerHeight - 13;
    const handoffLabels = node.handoffs.map(({role, task}) => `${role} for ${task}`).join(', ');
    const accessibleName = label + ', ' + role + (optional ? ', conditional step' : '')
      + (handoffLabels ? '. Delegates to ' + handoffLabels : '');
    return `<g class="workflow-node${optional ? ' optional' : ''}" role="button" tabindex="0" data-row="${rowIndex}" data-node="${nodeIndex}"
        aria-label="${escapeText(accessibleName)}" aria-controls="flow-note" aria-pressed="false">
      <rect class="workflow-box" x="${x}" y="${row.top}" width="${row.nodeWidth}" height="${row.height}" rx="7"/>
      <text class="workflow-action" x="${textX}" y="${row.top + 23}">${title}</text>
      <g class="workflow-actor" data-actor="${actorType}">
        <g class="workflow-glyph" transform="translate(${textX + 5} ${roleY - 5})">${glyph}</g>
        <text class="workflow-role" x="${textX + 16}" y="${roleY}">${escapeText(role)}</text>
      </g>
      ${drawHandoffs(node, row, roleY)}
    </g>`;
  }

  window.workflowFigure = (mode, id, expandedRow = -1, noteSpace = 0) => {
    const rows = layoutRows(mode, expandedRow, noteSpace);
    const height = rows.at(-1).bottom + rows.at(-1).extra + 12;
    const nodes = rows.map((row, i) => row.nodes.map((node, j) => drawNode(node, row, i, j, mode.optional?.[i])).join('')).join('');
    const connectors = rows.slice(1).map((row, i) => connect(rows[i], row, mode.forks?.[i + 1])).join('');
    const loop = mode.loop ? loopPath(rows[mode.loop[0]], rows[mode.loop[1]], mode.loopLabel || 'Repeat if needed') : '';
    const optionalPaths = Object.keys(mode.optional || {}).map(i => bypass(rows[i])).join('');
    const branches = Object.entries(mode.forks || {}).map(([i, caption]) =>
      `Paths (${caption}): ${mode.rows[i].map(([label]) => label).join(', ')}.`).join(' ');
    const retry = mode.loop ? ` From ${mode.rows[mode.loop[1]][0][0]}, the path can return to ${mode.rows[mode.loop[0]][0][0]}.` : '';
    const titleID = escapeText('workflow-title-' + id);
    const descID = escapeText('workflow-desc-' + id);
    const title = mode.name === 'Workflow' ? 'Skill workflow' : mode.name + ' workflow';
    return `<svg class="workflow-figure" viewBox="0 0 ${width} ${height}" role="group" aria-labelledby="${titleID}" aria-describedby="${descID}">
      <title id="${titleID}">${escapeText(title)}</title>
      <desc id="${descID}">${escapeText('Follow the arrows from top to bottom. Select a step to read its details. ' + branches + retry)}</desc>
      <style>${styles}</style>
      <g aria-hidden="true">${connectors}${loop}${optionalPaths}</g>
      ${nodes}
    </svg>`;
  };
})();
