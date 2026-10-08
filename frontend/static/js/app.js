const API_HOST = window.location.hostname || '127.0.0.1';
const API_PROTOCOL = window.location.protocol === 'https:' ? 'https:' : 'http:';
const API_BASE = `${API_PROTOCOL}//${API_HOST}:8000`;
const wait = (duration) => new Promise((resolve) => window.setTimeout(resolve, duration));
let machineType = 'dfa';
let machineMode = 'finite';
let machineKind = 'ends';
let machineSpec = null;
let automataRun = null;
let automataStep = 0;
let automataRunId = 0;
let automataTimer = null;
let automataResume = null;
let structureKind = 'stack';
let stackValues = [10, 20, 30];
let queueValues = [12, 24, 36];
let linkedValues = [8, 16, 24, 32];
let treeValues = [50, 30, 70, 20, 40, 60, 80];
let operationRunId = 0;

const epsilonSymbols = ['ε'];
const patternNames = { starts: 'Starts with 01', contains: 'Contains 01', ends: 'Ends in 01', 'nfa-contains': 'Contains 01 · NFA', epsilon: 'Epsilon-NFA example', 'pda-balanced': 'Balanced parentheses · PDA', 'tm-unary': 'Unary increment · Turing machine' };
Object.assign(patternNames, {
  'even-ones': 'Even number of ones · DFA', 'odd-ones': 'Odd number of ones · DFA',
  'exactly-two-ones': 'Exactly two ones · DFA', 'contains-101': 'Contains 101 · DFA',
  'binary-divisible-by-3': 'Binary value divisible by 3 · DFA', alternating: 'Alternating bits · DFA',
  regex: 'Regular expression · Thompson ε-NFA', 'pda-brackets': 'Balanced bracket types · PDA',
  'pda-anbn': 'aⁿbⁿ · deterministic PDA', 'pda-palindrome': 'Binary palindromes · NPDA',
  'cfg-anbn': 'Grammar · aⁿbⁿ', 'cfg-palindrome': 'Grammar · binary palindromes',
  'cfg-balanced': 'Grammar · balanced parentheses', 'cfg-equal-ab': 'Grammar · equal counts of a and b',
  'cfg-expressions': 'Grammar · arithmetic expressions', 'tm-binary-increment': 'Binary increment · Turing machine',
  'tm-palindrome': 'Binary palindrome decider · Turing machine',
});
const theoryTopics = {
  regular: ['Regular languages', 'A finite automaton has finite memory: its current state summarizes the prefix already read.', [['Equivalent models', 'DFA = NFA = ε-NFA = regular expression'], ['Closure', 'Union · intersection · complement · concatenation · star'], ['Decidable questions', 'Membership · emptiness · finiteness · equivalence']]],
  pda: ['Context-free languages', 'A pushdown automaton extends finite control with one unbounded last-in, first-out stack.', [['Language class', 'Nondeterministic PDAs recognize exactly the context-free languages'], ['Acceptance', 'By final state and/or empty stack; the convention is part of the machine'], ['Limitation', 'One stack cannot recognize {aⁿbⁿcⁿ | n ≥ 0}']]],
  tm: ['Turing machines', 'A single-tape machine reads and writes a tape, moves its head, and changes state according to a finite transition table.', [['Decider', 'Halts and answers yes or no on every input'], ['Recognizer', 'Accepts members; may loop forever on nonmembers'], ['This example', 'Runs with an explicit step limit; hitting it is not a proof of nontermination']]],
};
let grammarSpec = null;
let operationCategory = 'structures';

function makeMachine(kind) {
  if (kind === 'starts') return { states: ['q0', 'q1', 'q2', 'dead'], alphabet: ['0', '1'], initialState: 'q0', acceptingStates: ['q2'], transitions: [
    { from: 'q0', symbol: '0', to: 'q1' }, { from: 'q0', symbol: '1', to: 'dead' },
    { from: 'q1', symbol: '0', to: 'dead' }, { from: 'q1', symbol: '1', to: 'q2' },
    { from: 'q2', symbol: '0', to: 'q2' }, { from: 'q2', symbol: '1', to: 'q2' },
    { from: 'dead', symbol: '0', to: 'dead' }, { from: 'dead', symbol: '1', to: 'dead' },
  ] };
  if (kind === 'contains' || kind === 'nfa-contains') {
    const transitions = kind === 'contains' ? [
      { from: 'q0', symbol: '0', to: 'q1' }, { from: 'q0', symbol: '1', to: 'q0' },
      { from: 'q1', symbol: '0', to: 'q1' }, { from: 'q1', symbol: '1', to: 'q2' },
      { from: 'q2', symbol: '0', to: 'q2' }, { from: 'q2', symbol: '1', to: 'q2' },
    ] : [
      { from: 'q0', symbol: '0', to: 'q0' }, { from: 'q0', symbol: '1', to: 'q0' },
      { from: 'q0', symbol: '0', to: 'q1' }, { from: 'q1', symbol: '1', to: 'q2' },
      { from: 'q2', symbol: '0', to: 'q2' }, { from: 'q2', symbol: '1', to: 'q2' },
    ];
    return { states: ['q0', 'q1', 'q2'], alphabet: ['0', '1'], initialState: 'q0', acceptingStates: ['q2'], transitions };
  }
  if (kind === 'epsilon') return { states: ['q0', 'q1', 'q2', 'q3'], alphabet: ['0', '1'], initialState: 'q0', acceptingStates: ['q3'], transitions: [
    { from: 'q0', symbol: '0', to: 'q0' }, { from: 'q0', symbol: '1', to: 'q0' },
    { from: 'q0', symbol: 'ε', to: 'q1' }, { from: 'q1', symbol: '0', to: 'q2' },
    { from: 'q2', symbol: '1', to: 'q3' }, { from: 'q3', symbol: '0', to: 'q3' },
    { from: 'q3', symbol: '1', to: 'q3' },
  ] };
  return { states: ['q0', 'q1', 'q2'], alphabet: ['0', '1'], initialState: 'q0', acceptingStates: ['q2'], transitions: [
    { from: 'q0', symbol: '0', to: 'q1' }, { from: 'q0', symbol: '1', to: 'q0' },
    { from: 'q1', symbol: '0', to: 'q1' }, { from: 'q1', symbol: '1', to: 'q2' },
    { from: 'q2', symbol: '0', to: 'q1' }, { from: 'q2', symbol: '1', to: 'q0' },
  ] };
}

function playbackDelay() {
  const seconds = Number(document.getElementById('animation-seconds').value);
  return Number.isFinite(seconds) ? Math.min(3600, Math.max(0.1, seconds)) * 1000 : 700;
}

function machineAlphabet() {
  return machineSpec.inputAlphabet || machineSpec.alphabet || [];
}

function waitForAutomata(duration, runId) {
  if (runId !== automataRunId) return Promise.resolve();
  return new Promise((resolve) => { 
    automataResume = resolve;
    automataTimer = window.setTimeout(() => {
      automataTimer = null;
      automataResume = null;
      resolve();
    }, duration);
  });
}

function cancelAutomataWait() {
  if (automataTimer !== null) window.clearTimeout(automataTimer);
  automataTimer = null;
  if (automataResume) {
    const resume = automataResume;
    automataResume = null;
    resume();
  }
}

const operationDetails = {
  stack: ['Stack', 'DATA STRUCTURE', 'The newest item sits at the top and is the first one removed.'],
  queue: ['Queue', 'DATA STRUCTURE', 'Items join at the rear and leave from the front.'],
  'binary-search': ['Binary search', 'SEARCH ALGORITHM', 'Each comparison discards the half that cannot contain the target.'],
  'bubble-sort': ['Bubble sort', 'SORTING ALGORITHM', 'Adjacent values are compared; out-of-order pairs swap places.'],
  'linked-list': ['Linked list', 'DATA STRUCTURE', 'Nodes connect in order; insert, remove, or search by value.'],
  bst: ['Binary search tree', 'DATA STRUCTURE', 'Each value follows left for smaller and right for larger.'],
  'graph-bfs': ['Breadth-first search', 'GRAPH TRAVERSAL', 'Visit neighbors level by level using a queue.'],
  'graph-dfs': ['Depth-first search', 'GRAPH TRAVERSAL', 'Follow one branch deeply before backtracking.'],
  'linear-search': ['Linear search', 'SEARCH ALGORITHM', 'Check values in order until the target is found or the list ends.'],
  'selection-sort': ['Selection sort', 'SORTING ALGORITHM', 'Find the smallest remaining value and place it next.'],
  'insertion-sort': ['Insertion sort', 'SORTING ALGORITHM', 'Insert each next value into the already-sorted left section.'],
  'merge-sort': ['Merge sort', 'SORTING ALGORITHM', 'Split into smaller groups, then merge them in order.'],
  'quick-sort': ['Quick sort', 'SORTING ALGORITHM', 'Partition around a pivot, then sort each side.'],
  'tree-traversal': ['Tree traversals', 'TREE ALGORITHM', 'Visit every tree node in preorder, inorder, or postorder.'],
};

async function apiFetch(path, payload) {
  let response;
  for (let attempt = 0; attempt < 2; attempt += 1) {
    try {
      response = await fetch(`${API_BASE}${path}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      break;
    } catch (error) {
      if (attempt === 0) {
        await wait(350);
        continue;
      }
      throw new Error(`The learning API at ${API_BASE} is unavailable. Start it with: python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`);
    }
  }
  if (!response.ok) {
    let message = 'The operation could not be completed.';
    try { message = (await response.json()).detail || message; } catch { /* Keep the readable fallback. */ }
    throw new Error(message);
  }
  return response.json();
}

async function apiGet(path) {
  let response;
  for (let attempt = 0; attempt < 2; attempt += 1) {
    try {
      response = await fetch(`${API_BASE}${path}`);
      break;
    } catch (error) {
      if (attempt === 0) {
        await wait(350);
        continue;
      }
      throw new Error(`The learning API at ${API_BASE} is unavailable. Start it with: python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`);
    }
  }
  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try { detail = (await response.json()).detail || detail; } catch { /* Keep the status fallback. */ }
    throw new Error(`Could not load the automaton definition from ${API_BASE} (${detail}).`);
  }
  return response.json();
}

function setPill(element, text, tone = '') {
  element.textContent = text;
  element.className = `result-pill ${tone}`.trim();
}

function setAutomataMessage(text) {
  document.getElementById('automata-message').textContent = text;
}

function epsilonClosure(states) {
  const closure = new Set(states);
  const pending = [...states];
  while (pending.length) {
    const state = pending.pop();
    machineSpec.transitions.filter((transition) => transition.from === state && (!transition.symbol || epsilonSymbols.includes(transition.symbol))).forEach((transition) => {
      if (!closure.has(transition.to)) {
        closure.add(transition.to);
        pending.push(transition.to);
      }
    });
  }
  return [...closure];
}

function renderTape(input, consumed = -1) {
  const tape = document.getElementById('input-tape');
  tape.replaceChildren();
  if (!input) {
    const empty = document.createElement('span');
    empty.className = 'input-hint';
    empty.textContent = 'Empty string';
    tape.appendChild(empty);
    return;
  }
  [...input].forEach((symbol, index) => {
    const token = document.createElement('span');
    token.className = `tape-symbol${index < consumed ? ' consumed' : ''}${index === consumed ? ' current' : ''}`;
    token.textContent = symbol;
    tape.appendChild(token);
  });
}

function setActiveStates(states, finalTone = '') {
  document.querySelectorAll('.state').forEach((node) => {
    node.classList.remove('active', 'visited', 'accepted', 'rejected');
    if (states.includes(node.dataset.state)) node.classList.add(finalTone || 'active');
  });
}

function markEdge(fromStates, toStates, symbol) {
  document.querySelectorAll('.edge').forEach((edge) => edge.classList.remove('active'));
  fromStates.forEach((from) => toStates.forEach((to) => {
    if (machineSpec.transitions.some((item) => item.from === from && item.to === to && item.symbol === symbol)) {
      document.querySelectorAll('.edge').forEach((edge) => {
        if (edge.dataset.from === from && edge.dataset.to === to && edge.dataset.symbols.split(',').includes(symbol)) edge.classList.add('active');
      });
    }
  }));
}

function transitionLabel(transition) {
  if (machineMode === 'pda') return `${transition.read || 'ε'}, ${transition.pop || 'ε'} → ${transition.push || 'ε'}`;
  if (machineMode === 'turing') return `${transition.read} → ${transition.write}, ${transition.move}`;
  return transition.symbol || 'ε';
}

function markMachineTransitions(transitions) {
  document.querySelectorAll('.edge').forEach((edge) => edge.classList.remove('active'));
  document.querySelectorAll('.edge').forEach((edge) => {
    const edgeLabels = JSON.parse(edge.dataset.transitionLabels || '[]');
    if (transitions.some((transition) => edge.dataset.from === transition.from && edge.dataset.to === transition.to && edgeLabels.includes(transitionLabel(transition)))) edge.classList.add('active');
  });
}

function markEpsilonEdges(seedStates) {
  const reached = new Set(seedStates);
  const pending = [...seedStates];
  while (pending.length) {
    const from = pending.pop();
    machineSpec.transitions.filter((transition) => transition.from === from && (!transition.symbol || epsilonSymbols.includes(transition.symbol))).forEach((transition) => {
      document.querySelectorAll('.edge').forEach((edge) => {
        if (edge.dataset.from === transition.from && edge.dataset.to === transition.to) edge.classList.add('active');
      });
      if (!reached.has(transition.to)) {
        reached.add(transition.to);
        pending.push(transition.to);
      }
    });
  }
}

function stateLabelLines(state) {
  if (state.startsWith('{') && state.endsWith('}')) {
    const parts = state.slice(1, -1).split(',');
    if (parts.length > 2) {
      const split = Math.ceil(parts.length / 2);
      return [`{${parts.slice(0, split).join(',')},`, `${parts.slice(split).join(',')}}`];
    }
  }
  return [state];
}

function configureGraph() {
  machineSpec = machineSpec || makeMachine(machineKind);
  const edgeLayer = document.getElementById('automata-edges');
  const stateLayer = document.getElementById('automata-states');
  edgeLayer.replaceChildren();
  stateLayer.replaceChildren();
  const svgNS = 'http://www.w3.org/2000/svg';
  const stateRadius = 36;
  const columns = Math.min(5, machineSpec.states.length);
  const rows = Math.ceil(machineSpec.states.length / columns);
  const width = Math.max(620, columns * 150 + 100);
  const height = Math.max(300, rows === 1 ? 300 : rows * 150 + 80);
  const coordinates = new Map(machineSpec.states.map((state, index) => [state, {
    x: 80 + (index % columns) * 150,
    y: rows === 1 ? 150 : 85 + Math.floor(index / columns) * 150,
  }]));
  const startPoint = coordinates.get(machineSpec.initialState);
  if (startPoint) {
    const startArrow = document.createElementNS(svgNS, 'path');
    startArrow.classList.add('start-edge');
    startArrow.setAttribute('d', `M18 ${startPoint.y} L${startPoint.x - stateRadius - 3} ${startPoint.y}`);
    startArrow.setAttribute('marker-end', 'url(#arrow)');
    const startTitle = document.createElementNS(svgNS, 'title');
    startTitle.textContent = `Initial state: ${machineSpec.initialState}`;
    startArrow.appendChild(startTitle);
    edgeLayer.appendChild(startArrow);
  }
  const grouped = new Map();
  machineSpec.transitions.forEach((transition) => {
    const key = `${transition.from}\u0000${transition.to}`;
    if (!grouped.has(key)) grouped.set(key, []);
    grouped.get(key).push(transition.symbol || 'ε');
  });
  grouped.forEach((symbols, key) => {
    const [from, to] = key.split('\u0000');
    const edges = machineSpec.transitions.filter((transition) => transition.from === from && transition.to === to);
    const labels = edges.map(transitionLabel);
    const start = coordinates.get(from);
    const end = coordinates.get(to);
    let labelX = start.x;
    let labelY = start.y - 76;
    const group = document.createElementNS(svgNS, 'g');
    group.classList.add('edge-group');
    const path = document.createElementNS(svgNS, 'path');
    path.classList.add('edge');
    path.dataset.from = from;
    path.dataset.to = to;
    path.dataset.symbols = [...new Set(labels)].join(',');
    path.dataset.transitionLabels = JSON.stringify(labels);
    path.setAttribute('marker-end', 'url(#arrow)');
    const edgeTitle = document.createElementNS(svgNS, 'title');
    edgeTitle.textContent = `${from} to ${to} on ${[...new Set(labels)].join(', ')}`;
    group.appendChild(edgeTitle);
    if (from === to) path.setAttribute('d', `M${start.x - 24} ${start.y - 27} C${start.x - 52} ${start.y - 105} ${start.x + 52} ${start.y - 105} ${start.x + 24} ${start.y - 27}`);
    else {
      const dx = end.x - start.x;
      const dy = end.y - start.y;
      const length = Math.hypot(dx, dy);
      const sourceX = start.x + (dx / length) * (stateRadius + 2);
      const sourceY = start.y + (dy / length) * (stateRadius + 2);
      const targetX = end.x - (dx / length) * (stateRadius + 3);
      const targetY = end.y - (dy / length) * (stateRadius + 3);
      const sourceIndex = machineSpec.states.indexOf(from);
      const targetIndex = machineSpec.states.indexOf(to);
      const hasReverseEdge = machineSpec.transitions.some((transition) => transition.from === to && transition.to === from);
      const skipsStates = Math.abs(sourceIndex - targetIndex) > 1;
      const bend = hasReverseEdge ? 42 : skipsStates ? (sourceIndex < targetIndex ? -112 : 112) : 0;
      const middleX = (sourceX + targetX) / 2 - (dy / length) * bend;
      const middleY = (sourceY + targetY) / 2 + (dx / length) * bend;
      path.setAttribute('d', `M${sourceX} ${sourceY} Q${middleX} ${middleY} ${targetX} ${targetY}`);
      labelX = (sourceX + 2 * middleX + targetX) / 4;
      labelY = (sourceY + 2 * middleY + targetY) / 4 - Math.sign(bend || 1) * 14;
    }
    group.appendChild(path);
    const label = document.createElementNS(svgNS, 'text');
    label.classList.add('edge-label');
    label.setAttribute('x', String(labelX));
    label.setAttribute('y', String(labelY));
    const labelLines = machineMode === 'finite' ? [[...new Set(labels)].join(', ')] : [...new Set(labels)];
    labelLines.forEach((line, index) => {
      const span = document.createElementNS(svgNS, 'tspan');
      span.setAttribute('x', String(labelX));
      span.setAttribute('dy', index === 0 ? String(-(labelLines.length - 1) * 7) : '14');
      span.textContent = line;
      label.appendChild(span);
    });
    group.appendChild(label);
    edgeLayer.appendChild(group);
  });
  machineSpec.states.forEach((state, index) => {
    const point = coordinates.get(state);
    const group = document.createElementNS(svgNS, 'g');
    group.classList.add('state');
    group.dataset.state = state;
    group.dataset.index = String(index);
    const acceptingStates = machineSpec.acceptingStates || (machineSpec.acceptState ? [machineSpec.acceptState] : []);
    group.setAttribute('role', 'img');
    group.setAttribute('aria-label', `${state}${state === machineSpec.initialState ? ', initial state' : ''}${acceptingStates.includes(state) ? ', accepting state' : ''}`);
    const stateTitle = document.createElementNS(svgNS, 'title');
    stateTitle.textContent = `${state}${state === machineSpec.initialState ? ' · initial state' : ''}${acceptingStates.includes(state) ? ' · accepting state' : ''}`;
    group.appendChild(stateTitle);
    const outer = document.createElementNS(svgNS, 'circle');
    outer.setAttribute('cx', String(point.x));
    outer.setAttribute('cy', String(point.y));
    outer.setAttribute('r', String(stateRadius));
    group.appendChild(outer);
    if (acceptingStates.includes(state)) {
      group.classList.add('accepting');
      const inner = document.createElementNS(svgNS, 'circle');
      inner.classList.add('inner-ring');
      inner.setAttribute('cx', String(point.x));
      inner.setAttribute('cy', String(point.y));
      inner.setAttribute('r', String(stateRadius - 7));
      group.appendChild(inner);
    }
    const label = document.createElementNS(svgNS, 'text');
    label.classList.add('state-label');
    label.setAttribute('x', String(point.x));
    const labelLines = stateLabelLines(state);
    const widestLine = Math.max(...labelLines.map((line) => line.length));
    const fontSize = Math.max(8, Math.min(15, Math.floor(58 / (widestLine * 0.58))));
    label.style.fontSize = `${fontSize}px`;
    label.setAttribute('y', String(point.y + 4 - (labelLines.length - 1) * (fontSize * 0.55)));
    label.setAttribute('font-size', String(fontSize));
    labelLines.forEach((line, lineIndex) => {
      const span = document.createElementNS(svgNS, 'tspan');
      span.setAttribute('x', String(point.x));
      span.setAttribute('dy', lineIndex === 0 ? '0' : String(fontSize * 1.1));
      span.textContent = line;
      label.appendChild(span);
    });
    group.appendChild(label);
    stateLayer.appendChild(group);
  });
  document.getElementById('automata-graph').setAttribute('viewBox', `0 0 ${width} ${height}`);
  document.getElementById('automata-graph').setAttribute('width', String(width));
  document.getElementById('automata-graph').setAttribute('height', String(height));
}

function setTrack(length, completed) {
  const track = document.getElementById('automata-step-track');
  track.replaceChildren();
  for (let index = 0; index < Math.max(length, 1); index += 1) {
    const dot = document.createElement('span');
    dot.className = `step-dot${index < completed ? ' done' : ''}`;
    track.appendChild(dot);
  }
}

function prepareAutomataView() {
  cancelAutomataWait();
  automataRunId += 1;
  const input = document.getElementById('automata-input').value;
  renderTape(input);
  const initialStates = machineMode === 'finite' && machineType === 'nfa' ? epsilonClosure([machineSpec.initialState]) : [machineSpec.initialState];
  setActiveStates(initialStates);
  document.querySelectorAll('.edge').forEach((edge) => edge.classList.remove('active'));
  document.getElementById('tape-position').textContent = input ? `${input.length} symbols to read` : 'Empty input';
  document.getElementById('automata-step-count').innerHTML = '0 <small>/ 0</small>';
  document.getElementById('automata-step-detail').textContent = machineMode === 'pda'
    ? 'The highlighted configuration shows the current PDA state and stack.'
    : machineMode === 'turing'
      ? 'The head reads one tape cell, applies a transition, writes, and moves.'
      : `The start arrow points to ${machineSpec.initialState}. The highlighted state moves as each symbol is read.`;
  setTrack([...input].length, 0);
  setAutomataMessage('Machine ready. Press Run to process the string.');
  setPill(document.getElementById('automata-result'), 'Not run');
  automataRun = null;
  automataStep = 0;
  renderMachineExtra();
}

function renderPdaConfigurations(configurations) {
  const extra = document.getElementById('machine-extra');
  extra.replaceChildren();
  const heading = document.createElement('p');
  heading.className = 'machine-extra-title';
  heading.textContent = 'Active state and stack configurations · top at top';
  const row = document.createElement('div');
  row.className = 'pda-configurations';
  configurations.forEach((configuration, index) => {
    const card = document.createElement('div');
    card.className = 'pda-configuration';
    card.style.animationDelay = `${Math.min(index, 8) * 35}ms`;
    const state = document.createElement('span');
    state.className = 'pda-state-chip';
    state.textContent = configuration.state;
    const stack = document.createElement('div');
    stack.className = 'pda-stack';
    configuration.stack.forEach((symbol) => {
      const cell = document.createElement('span');
      cell.className = 'pda-stack-symbol';
      cell.textContent = symbol;
      stack.appendChild(cell);
    });
    if (!configuration.stack.length) {
      const empty = document.createElement('span');
      empty.className = 'input-hint';
      empty.textContent = 'empty';
      stack.appendChild(empty);
    }
    card.append(state, stack);
    row.appendChild(card);
  });
  extra.append(heading, row);
}

function renderTuringTape(tape) {
  const extra = document.getElementById('machine-extra');
  extra.replaceChildren();
  const heading = document.createElement('p');
  heading.className = 'machine-extra-title';
  heading.textContent = 'WORK TAPE · head shown below its current cell';
  const scroll = document.createElement('div');
  scroll.className = 'tm-tape-scroll';
  const row = document.createElement('div');
  row.className = 'tm-tape';
  tape.forEach((cell) => {
    const wrapper = document.createElement('div');
    wrapper.className = 'tm-cell-wrap';
    const node = document.createElement('div');
    node.className = `tm-cell${cell.head ? ' head' : ''}`;
    node.textContent = cell.symbol === machineSpec.blankSymbol ? '□' : cell.symbol;
    const index = document.createElement('small');
    index.textContent = cell.index;
    node.appendChild(index);
    wrapper.appendChild(node);
    if (cell.head) {
      const marker = document.createElement('span');
      marker.className = 'tm-head-marker';
      marker.textContent = '▲ HEAD';
      wrapper.appendChild(marker);
    }
    row.appendChild(wrapper);
  });
  scroll.appendChild(row);
  extra.append(heading, scroll);
}

function renderMachineExtra() {
  const input = document.getElementById('automata-input').value;
  if (machineMode === 'pda') {
    renderPdaConfigurations([{ state: machineSpec.initialState, stack: [machineSpec.initialStackSymbol] }]);
  } else if (machineMode === 'turing') {
    const left = -3;
    const right = Math.max(input.length + 2, 3);
    renderTuringTape(Array.from({ length: right - left + 1 }, (_, offset) => {
      const index = left + offset;
      return { index, symbol: input[index] || machineSpec.blankSymbol, head: index === 0 };
    }));
  } else if (machineSpec.equivalenceClasses || machineSpec.componentStates) {
    const extra = document.getElementById('machine-extra');
    extra.replaceChildren();
    const heading = document.createElement('p');
    heading.className = 'machine-extra-title';
    heading.textContent = machineSpec.equivalenceClasses ? 'MINIMIZATION · MERGED EQUIVALENCE CLASSES' : 'PRODUCT CONSTRUCTION · COMPONENT STATE PAIRS';
    const row = document.createElement('div');
    row.className = 'dfa-construction-details';
    if (machineSpec.equivalenceClasses) {
      machineSpec.equivalenceClasses.forEach((members, index) => {
        const item = document.createElement('div');
        item.className = 'dfa-class-card';
        const label = document.createElement('span');
        label.textContent = `M${index}`;
        const states = document.createElement('small');
        states.textContent = `{ ${members.join(', ')} }`;
        item.append(label, states);
        row.appendChild(item);
      });
    } else {
      Object.entries(machineSpec.componentStates).forEach(([state, members]) => {
        const item = document.createElement('div');
        item.className = 'dfa-class-card';
        const label = document.createElement('span');
        label.textContent = state;
        const states = document.createElement('small');
        states.textContent = `( ${members.join(', ')} )`;
        item.append(label, states);
        row.appendChild(item);
      });
    }
    extra.append(heading, row);
  } else {
    document.getElementById('machine-extra').replaceChildren();
  }
}

async function requestAutomataRun() {
  const input = document.getElementById('automata-input').value;
  if ([...input].some((symbol) => !machineAlphabet().includes(symbol))) {
    setAutomataMessage(`Use only ${machineAlphabet().join(' and ')}. The machine has not started.`);
    setPill(document.getElementById('automata-result'), 'Invalid input', 'warning');
    return false;
  }
  const payload = {
    ...machineSpec, inputString: input,
  };
  try {
    const endpoint = machineMode === 'pda' ? '/api/automata/run-pda'
      : machineMode === 'turing' ? '/api/automata/run-turing'
        : machineType === 'nfa' ? '/api/automata/run-nfa' : '/api/automata/run';
    const response = await apiFetch(endpoint, payload);
    automataRun = { input, result: response.result };
    automataStep = 0;
    prepareAutomataView();
    automataRun = { input, result: response.result };
    return true;
  } catch (error) {
    setAutomataMessage(error.message);
    setPill(document.getElementById('automata-result'), 'Simulation error', 'warning');
    return false;
  }
}

function showAutomataStep() {
  if (!automataRun) return false;
  const { input, result } = automataRun;
  const count = input.length;
  const detail = document.getElementById('automata-step-detail');
  if (machineMode === 'pda') {
    if (automataStep >= result.trace.length) {
      const accepted = result.accepted;
      const finals = result.finalConfigurations;
      const finalStates = [...new Set(finals.map((configuration) => configuration.state))];
      setActiveStates(finalStates, accepted ? 'accepted' : 'rejected');
      renderPdaConfigurations(finals);
      document.getElementById('tape-position').textContent = 'Input fully read';
      document.getElementById('automata-step-count').innerHTML = `${count} <small>/ ${count}</small>`;
      detail.textContent = accepted ? `Accepted by ${result.acceptanceMode.replaceAll('_', ' ')}.` : `Rejected by ${result.acceptanceMode.replaceAll('_', ' ')}; no accepting configuration remains.`;
      setAutomataMessage(result.explanation);
      setPill(document.getElementById('automata-result'), accepted ? 'Accepted' : 'Rejected', accepted ? 'accepted' : 'rejected');
      return false;
    }
    const frame = result.trace[automataStep];
    const states = [...new Set(frame.configurations.map((configuration) => configuration.state))];
    setActiveStates(states);
    markMachineTransitions(frame.transitions || []);
    renderPdaConfigurations(frame.configurations);
    renderTape(input, frame.step === 0 ? -1 : frame.step);
    document.getElementById('tape-position').textContent = frame.step === 0 ? 'Initial epsilon closure' : `Consumed ${frame.step} of ${count}`;
    document.getElementById('automata-step-count').innerHTML = `${frame.step} <small>/ ${count}</small>`;
    detail.textContent = frame.step === 0 ? `Begin in ${machineSpec.initialState} with ${machineSpec.initialStackSymbol} at the bottom of the stack; follow any enabled ε-rules.` : `After reading ${frame.read}, ${frame.configurations.length} configuration${frame.configurations.length === 1 ? '' : 's'} remain. Stack tops are shown above.`;
    setAutomataMessage(frame.configurations.length ? `PDA has ${frame.configurations.length} active configuration${frame.configurations.length === 1 ? '' : 's'}.` : 'No valid PDA transition remains for this input.');
    setTrack(count, frame.step);
    setPill(document.getElementById('automata-result'), 'Running');
    automataStep += 1;
    return true;
  }
  if (machineMode === 'turing') {
    if (automataStep >= result.trace.length) {
      setActiveStates([result.finalState], result.accepted ? 'accepted' : 'rejected');
      renderTuringTape(result.tape);
      document.getElementById('tape-position').textContent = `Machine halted after ${result.steps} step${result.steps === 1 ? '' : 's'}`;
      document.getElementById('automata-step-count').innerHTML = `${result.steps} <small>steps</small>`;
      detail.textContent = `${result.finalState}: head at tape cell ${result.head}.`;
      setAutomataMessage(result.explanation);
      setPill(document.getElementById('automata-result'), result.accepted ? 'Accepted' : result.halted ? 'Rejected' : 'Step limit', result.accepted ? 'accepted' : 'rejected');
      return false;
    }
    const frame = result.trace[automataStep];
    setActiveStates([frame.state]);
    if (frame.previousState) markMachineTransitions([{ from: frame.previousState, to: frame.state, read: frame.read, write: frame.write, move: frame.move }]);
    renderTuringTape(frame.tape);
    document.getElementById('tape-position').textContent = frame.step === 0 ? `Head at cell ${frame.head}` : `Step ${frame.step} · head at cell ${frame.head}`;
    document.getElementById('automata-step-count').innerHTML = `${frame.step} <small>/ ${result.steps}</small>`;
    detail.textContent = frame.step === 0 ? `Start in ${frame.state}; head scans input from cell 0. Blank cells display as □.` : `Read ${frame.read === machineSpec.blankSymbol ? 'blank □' : frame.read}, write ${frame.write === machineSpec.blankSymbol ? 'blank □' : frame.write}, move ${frame.move === 'S' ? 'stay' : frame.move === 'R' ? 'right' : 'left'}.`;
    setAutomataMessage(frame.step === 0 ? 'Initial tape configuration.' : `${frame.previousState} → ${frame.state}: write ${frame.write === machineSpec.blankSymbol ? '□' : frame.write}, move ${frame.move}.`);
    setTrack(Math.max(result.steps, 1), frame.step);
    setPill(document.getElementById('automata-result'), 'Running');
    automataStep += 1;
    return true;
  }
  if (automataStep >= count) {
    const accepted = result.accepted;
    const finals = Array.isArray(result.finalState) ? result.finalState : [result.finalState];
    setActiveStates(finals, accepted ? 'accepted' : 'rejected');
    document.getElementById('tape-position').textContent = 'Input fully read';
    document.getElementById('automata-step-count').innerHTML = `${count} <small>/ ${count}</small>`;
    detail.textContent = accepted ? `Accepted: ${finals.join(', ')} ${finals.length === 1 ? 'is' : 'include'} an accepting state.` : 'Rejected: no active accepting state remains after reading the input.';
    setAutomataMessage(result.explanation);
    setPill(document.getElementById('automata-result'), accepted ? 'Accepted' : 'Rejected', accepted ? 'accepted' : 'rejected');
    return false;
  }

  const index = automataStep;
  const previous = result.visitedStates[index];
  const next = result.visitedStates[index + 1] || [];
  const fromStates = Array.isArray(previous) ? previous : [previous];
  const toStates = Array.isArray(next) ? next : [next];
  const symbol = input[index];
  setActiveStates(toStates.filter(Boolean));
  markEdge(fromStates.filter(Boolean), toStates.filter(Boolean), symbol);
  if (machineType === 'nfa') markEpsilonEdges(result.executionTrace[index]?.nextStates || []);
  renderTape(input, index);
  document.getElementById('tape-position').textContent = `Reading symbol ${index + 1} of ${count}`;
  document.getElementById('automata-step-count').innerHTML = `${index + 1} <small>/ ${count}</small>`;
  const currentLabel = fromStates.join(', ') || 'no active state';
  const nextLabel = toStates.join(', ') || 'no active state';
  const stepTrace = result.executionTrace[index];
  const epsilonNote = stepTrace?.epsilonClosure?.length ? ` Epsilon closure also activates ${stepTrace.epsilonClosure.join(', ')}.` : '';
  detail.textContent = `${machineType.toUpperCase()} reads ${symbol}: ${currentLabel} ${fromStates.length > 1 ? 'branch' : 'moves'} to ${nextLabel}.${epsilonNote}`;
  setAutomataMessage(`Symbol ${symbol} consumed. ${toStates.length ? `Active state${toStates.length === 1 ? '' : 's'}: ${nextLabel}.` : 'There is no matching transition.'}`);
  setTrack(count, index + 1);
  setPill(document.getElementById('automata-result'), 'Running');
  automataStep += 1;
  return true;
}

async function playAutomata() {
  if (!automataRun && !(await requestAutomataRun())) return;
  const runId = automataRunId;
  const runButton = document.getElementById('run-automata');
  runButton.disabled = true;
  try {
    const frameCount = machineMode === 'finite' ? automataRun.input.length : automataRun.result.trace.length;
    while (runId === automataRunId && automataStep < frameCount) {
      showAutomataStep();
      if (runId === automataRunId && automataStep < frameCount) await waitForAutomata(playbackDelay(), runId);
    }
    if (runId === automataRunId) showAutomataStep();
  } finally { runButton.disabled = false; }
}

async function stepAutomata() {
  if (!automataRun && !(await requestAutomataRun())) return;
  showAutomataStep();
}

function renderTheory(machine) {
  const group = machine.startsWith('pda-') ? 'pda' : machine.startsWith('tm-') ? 'tm' : 'regular';
  const [heading, baseDescription, facts] = theoryTopics[group];
  const description = machineSpec.description || baseDescription;
  const title = group === 'regular' && machineType === 'nfa' ? 'Nondeterministic finite automaton' : heading;
  document.getElementById('theory-title').textContent = title;
  document.getElementById('theory-description').textContent = description;
  const factList = document.getElementById('theory-facts');
  factList.replaceChildren();
  facts.forEach(([term, explanation]) => {
    const label = document.createElement('dt');
    const value = document.createElement('dd');
    label.textContent = term;
    value.textContent = explanation;
    factList.append(label, value);
  });
}

function renderGrammarDefinition(grammar) {
  grammarSpec = grammar;
  document.getElementById('grammar-title').textContent = grammar.name;
  document.getElementById('grammar-description').textContent = grammar.description;
  const lines = Object.entries(grammar.productions).map(([lhs, alternatives]) => `${lhs} → ${alternatives.map((rhs) => rhs.length ? rhs.join('') : 'ε').join(' | ')}`);
  document.getElementById('grammar-productions').textContent = lines.join('\n');
  document.getElementById('grammar-input').value = grammar.examples.accept;
  document.getElementById('grammar-chart').replaceChildren();
  document.getElementById('grammar-result').textContent = 'Enter a string, then parse it against this grammar.';
}

async function updateMachine(machine) {
  machineKind = machine;
  const grammarIds = {
    'cfg-anbn': 'anbn', 'cfg-palindrome': 'binary-palindromes', 'cfg-balanced': 'balanced-parentheses',
    'cfg-equal-ab': 'equal-ab', 'cfg-expressions': 'expressions',
  };
  const pdaIds = {
    'pda-balanced': 'balanced-parentheses', 'pda-brackets': 'balanced-brackets',
    'pda-anbn': 'anbn', 'pda-palindrome': 'binary-palindrome',
  };
  const tmIds = {
    'tm-unary': 'unary-increment', 'tm-binary-increment': 'binary-increment',
    'tm-palindrome': 'binary-palindrome',
  };
  const grammarWorkspace = document.getElementById('grammar-workspace');
  const automataLayout = document.querySelector('.automata-layout');
  const grammarId = grammarIds[machine];
  const regexBuilder = document.getElementById('regex-builder');
  regexBuilder.hidden = machine !== 'regex';
  if (grammarId) {
    machineMode = 'grammar';
    automataLayout.hidden = true;
    grammarWorkspace.hidden = false;
    document.getElementById('theory-panel').hidden = true;
    try {
      renderGrammarDefinition(await apiGet(`/api/automata/grammars/${grammarId}`));
    } catch (error) {
      document.getElementById('grammar-result').textContent = error.message;
    }
    return;
  }

  grammarWorkspace.hidden = true;
  automataLayout.hidden = false;
  document.getElementById('theory-panel').hidden = false;
  machineMode = pdaIds[machine] ? 'pda' : tmIds[machine] ? 'turing' : 'finite';
  try {
    if (machine === 'regex') {
      machineSpec = await apiFetch('/api/automata/regex/compile', { expression: document.getElementById('regex-expression').value });
    } else {
      const definitionPath = machineMode === 'pda' ? `/api/automata/models/pda/${pdaIds[machine]}`
        : machineMode === 'turing' ? `/api/automata/models/turing/${tmIds[machine]}`
          : `/api/automata/patterns/${encodeURIComponent(machine)}`;
      machineSpec = await apiGet(definitionPath);
    }
  } catch (error) {
    setAutomataMessage(error.message);
    setPill(document.getElementById('automata-result'), 'Definition error', 'warning');
    return;
  }
  machineType = machineMode !== 'finite' ? machineMode : machineSpec.nondeterministic ? 'nfa' : 'dfa';
  document.getElementById('machine-title').textContent = machine === 'epsilon' ? 'Epsilon-NFA: contains 01'
    : machine === 'regex' ? `Thompson ε-NFA: ${machineSpec.sourceExpression}`
      : patternNames[machine] || 'Finite automaton';
  document.getElementById('pattern-heading').textContent = patternNames[machine] || 'Regular language membership';
  document.getElementById('automata-input').value = machineSpec.inputString || (machine === 'starts' ? '0110' : machine === 'epsilon' ? '10101' : machine === 'nfa-contains' ? '101' : machine === 'contains' ? '1010' : machine === 'binary-divisible-by-3' ? '110' : machine === 'alternating' ? '0101' : '1101');
  document.getElementById('challenge-input').value = document.getElementById('automata-input').value;
  const inputLabel = machineMode === 'pda' ? 'PDA input string' : machineMode === 'turing' ? 'Turing machine input string' : 'Input string';
  document.getElementById('automata-input').setAttribute('aria-label', inputLabel);
  document.querySelector('.input-hint').textContent = `Alphabet: ${machineAlphabet().join(', ')}`;
  document.getElementById('pattern-help').textContent = machineMode === 'pda'
    ? machineSpec.description || 'The PDA processes input while updating its stack; the selected acceptance convention determines membership.'
    : machineMode === 'turing'
      ? machineSpec.description || 'The Turing machine reads and writes tape cells until it halts or reaches the step limit.'
      : machine === 'regex'
        ? `Compiled with ${machineSpec.construction}. Test strings over ${machineAlphabet().join(', ')}.`
        : machineSpec.description || 'Test a string over this exact finite alphabet; the empty string is also evaluated.';
  document.getElementById('convert-automata').disabled = machineType !== 'nfa';
  document.getElementById('finite-tools').hidden = machineMode !== 'finite';
  ['complete-automata', 'complement-automata', 'minimize-automata', 'equivalence-automata', 'product-automata'].forEach((id) => {
    document.getElementById(id).disabled = machineMode !== 'finite' || machineType !== 'dfa';
  });
  renderTheory(machine);
  configureGraph();
  prepareAutomataView();
}

async function parseGrammarInput() {
  if (!grammarSpec) return;
  const result = document.getElementById('grammar-result');
  const chart = document.getElementById('grammar-chart');
  result.textContent = 'Parsing…';
  chart.replaceChildren();
  try {
    const parsed = await apiFetch('/api/automata/grammars/parse', { grammarId: grammarSpec.grammarId, inputString: document.getElementById('grammar-input').value });
    result.textContent = parsed.accepted ? 'Accepted · the whole input is generated by this grammar.' : 'Rejected · no complete derivation covers the whole input.';
    result.className = `grammar-result ${parsed.accepted ? 'accepted' : 'rejected'}`;
    parsed.chart.forEach((column) => {
      const card = document.createElement('section');
      card.className = 'chart-column';
      const heading = document.createElement('h3');
      heading.textContent = `Chart ${column.position} · ${column.items.length} items`;
      const list = document.createElement('ul');
      column.items.slice(0, 16).forEach((item) => {
        const row = document.createElement('li');
        row.textContent = item;
        list.appendChild(row);
      });
      card.append(heading, list);
      if (column.items.length > 16) {
        const details = document.createElement('details');
        const summary = document.createElement('summary');
        summary.textContent = `Show ${column.items.length - 16} more items`;
        const more = document.createElement('ul');
        column.items.slice(16).forEach((item) => {
          const row = document.createElement('li');
          row.textContent = item;
          more.appendChild(row);
        });
        details.append(summary, more);
        card.appendChild(details);
      }
      chart.appendChild(card);
    });
  } catch (error) {
    result.textContent = error.message;
    result.className = 'grammar-result rejected';
  }
}

function setAutomataOperationMessage(text, tone = '') {
  const output = document.getElementById('automata-operation-output');
  output.textContent = text;
  output.className = `automata-operation-output ${tone}`.trim();
}

async function applyDfaOperation(endpoint, description) {
  try {
    machineSpec = await apiFetch(endpoint, machineSpec);
    machineType = 'dfa';
    document.getElementById('machine-title').textContent = `${description} · ${machineSpec.states.length} states`;
    configureGraph();
    prepareAutomataView();
    setAutomataOperationMessage(machineSpec.explanation || `${description} completed.`, 'success');
  } catch (error) {
    setAutomataOperationMessage(error.message, 'error');
  }
}

async function checkDfaEquivalence() {
  try {
    const other = await apiGet(`/api/automata/patterns/${encodeURIComponent(document.getElementById('compare-machine').value)}`);
    const result = await apiFetch('/api/automata/equivalence', { left: machineSpec, right: other });
    const counterexample = result.counterexample === '' ? 'ε' : result.counterexample;
    setAutomataOperationMessage(result.equivalent
      ? `Equivalent: both machines accept exactly the same language. Checked ${result.productTrace.length} reachable product states.`
      : `Not equivalent. Shortest distinguishing string: “${counterexample}”. Current DFA ${result.leftAccepts ? 'accepts' : 'rejects'} it; comparison DFA ${result.rightAccepts ? 'accepts' : 'rejects'} it.`, result.equivalent ? 'success' : 'error');
  } catch (error) {
    setAutomataOperationMessage(error.message, 'error');
  }
}

async function buildDfaProduct() {
  try {
    const other = await apiGet(`/api/automata/patterns/${encodeURIComponent(document.getElementById('compare-machine').value)}`);
    const operation = document.getElementById('product-operation').value;
    machineSpec = await apiFetch('/api/automata/product', { left: machineSpec, right: other, operation });
    machineType = 'dfa';
    document.getElementById('machine-title').textContent = `${operation[0].toUpperCase()}${operation.slice(1)} product DFA · ${machineSpec.states.length} reachable states`;
    configureGraph();
    prepareAutomataView();
    setAutomataOperationMessage(`Built the reachable product for ${operation}. Product states are pairs from the two input DFAs.`, 'success');
  } catch (error) {
    setAutomataOperationMessage(error.message, 'error');
  }
}

async function convertAutomata() {
  if (machineType !== 'nfa') return;
  try {
    const response = await apiFetch('/api/automata/convert', machineSpec);
    machineSpec = response.result;
    machineType = 'dfa';
    document.getElementById('machine-title').textContent = `Converted DFA · ${machineSpec.states.length} states`;
    document.getElementById('convert-automata').disabled = false;
    configureGraph();
    prepareAutomataView();
    setAutomataMessage(`Subset construction created ${machineSpec.states.length} DFA states from the NFA state subsets.`);
  } catch (error) {
    setAutomataMessage(error.message);
  }
}

function renderStack() {
  const stage = document.getElementById('structure-stage');
  stage.classList.remove('tree-stage');
  stage.replaceChildren();
  const area = document.createElement('div');
  area.className = 'array-visual';
  const stack = document.createElement('div');
  stack.className = 'stack-view';
  stackValues.forEach((value, index) => {
    const cell = document.createElement('div');
    cell.className = `data-cell${index === stackValues.length - 1 ? ' newest' : ''}`;
    cell.textContent = value;
    stack.appendChild(cell);
  });
  area.appendChild(stack);
  const caption = document.createElement('div');
  caption.className = 'structure-caption';
  caption.textContent = stackValues.length ? 'TOP: most recently added' : 'Stack is empty';
  area.appendChild(caption);
  stage.appendChild(area);
}

function renderQueue() {
  const stage = document.getElementById('structure-stage');
  stage.classList.remove('tree-stage');
  stage.replaceChildren();
  const area = document.createElement('div');
  area.className = 'array-visual';
  const frame = document.createElement('div');
  frame.className = 'queue-frame';
  queueValues.forEach((value) => {
    const item = document.createElement('div');
    item.className = 'queue-item';
    item.textContent = value;
    frame.appendChild(item);
  });
  area.appendChild(frame);
  const markers = document.createElement('div');
  markers.className = 'queue-markers';
  markers.innerHTML = '<span>← Front · leaves first</span><span>Rear · joins here →</span>';
  area.appendChild(markers);
  if (!queueValues.length) {
    const empty = document.createElement('div');
    empty.className = 'structure-caption';
    empty.textContent = 'Queue is empty';
    area.appendChild(empty);
  }
  stage.appendChild(area);
}

function renderArray(values, options = {}) {
  const stage = document.getElementById('structure-stage');
  stage.classList.remove('tree-stage');
  stage.replaceChildren();
  const area = document.createElement('div');
  area.className = 'array-visual';
  const cells = document.createElement('div');
  cells.className = 'array-cells';
  values.forEach((value, index) => {
    const cell = document.createElement('div');
    let state = 'array-cell';
    if (options.low !== undefined && (index < options.low || index > options.high)) state += ' inactive';
    if (options.mid === index) state += options.found ? ' found' : ' mid';
    if (options.pair?.includes(index)) state += ' comparing';
    if (options.sorted) state += ' sorted';
    cell.className = state;
    cell.textContent = value;
    const indexTag = document.createElement('small');
    indexTag.textContent = index;
    cell.appendChild(indexTag);
    cells.appendChild(cell);
  });
  area.appendChild(cells);
  if (options.low !== undefined && values.length) {
    const rail = document.createElement('div');
    rail.className = 'range-rail';
    rail.style.setProperty('--left', `${(options.low / values.length) * 100}%`);
    rail.style.setProperty('--right', `${((values.length - options.high - 1) / values.length) * 100}%`);
    const left = document.createElement('span');
    left.className = 'low-label';
    left.textContent = `LOW ${options.low}`;
    const right = document.createElement('span');
    right.className = 'high-label';
    right.textContent = `HIGH ${options.high}`;
    rail.append(left, right);
    area.appendChild(rail);
  }
  stage.appendChild(area);
}

function setStructureMessage(text, result = 'Ready', tone = '') {
  document.getElementById('structure-message').textContent = text;
  setPill(document.getElementById('structure-result'), result, tone);
}

function parseNumbers(input) {
  const values = input.split(/[\s,]+/).filter(Boolean).map(Number);
  if (!values.length || values.some((value) => !Number.isFinite(value) || !Number.isInteger(value))) {
    throw new Error('Enter one or more whole numbers, separated by commas.');
  }
  return values;
}

function renderOperationControls() {
  const controls = document.getElementById('operation-controls');
  controls.replaceChildren();
  const addField = (labelText, id, value, wide = false) => {
    const wrapper = document.createElement('label');
    wrapper.className = `control-field${wide ? ' wide' : ''}`;
    wrapper.textContent = labelText;
    const input = document.createElement('input');
    input.id = id;
    input.value = value;
    wrapper.appendChild(input);
    controls.appendChild(wrapper);
  };
  const addButton = (text, handler, primary = false) => {
    const button = document.createElement('button');
    button.className = `control-button${primary ? ' primary' : ''}`;
    button.textContent = text;
    button.addEventListener('click', handler);
    controls.appendChild(button);
  };

  if (structureKind === 'stack') {
    addField('Value', 'structure-value', '42');
    addButton('Push onto top', () => runStackOperation('stack_push'), true);
    addButton('Pop from top', () => runStackOperation('stack_pop'));
    addButton('Peek at top', () => runStackOperation('stack_peek'));
    renderStack();
  } else if (structureKind === 'queue') {
    addField('Value', 'structure-value', '48');
    addButton('Enqueue at rear', () => runQueueOperation('queue_enqueue'), true);
    addButton('Dequeue from front', () => runQueueOperation('queue_dequeue'));
    addButton('Inspect front', () => runQueueOperation('queue_front'));
    addButton('Inspect rear', () => runQueueOperation('queue_rear'));
    renderQueue();
  } else if (structureKind === 'binary-search') {
    addField('Sorted input values', 'array-values', '4, 7, 9, 10, 12, 15, 20', true);
    addField('Target', 'array-target', '12');
    addButton('Run search', runBinarySearch, true);
    renderArray([4, 7, 9, 10, 12, 15, 20]);
  } else if (structureKind === 'linear-search') {
    addField('Values', 'array-values', '8, 3, 6, 2, 7', true);
    addField('Target', 'array-target', '6');
    addButton('Search in order', runLinearSearch, true);
    renderArray([8, 3, 6, 2, 7]);
  } else if (structureKind.endsWith('-sort')) {
    addField('Input values', 'array-values', '8, 3, 6, 2, 7', true);
    addButton('Sort step by step', runSort, true);
    renderArray([8, 3, 6, 2, 7]);
  } else if (structureKind === 'linked-list') {
    addField('Values', 'structure-values', linkedValues.join(', '), true);
    addField('Value', 'structure-value', '18');
    addField('Position', 'structure-position', '2');
    addButton('Insert at head', () => runLinkedList('linked_list_insert_beginning'));
    addButton('Insert at tail', () => runLinkedList('linked_list_insert'), true);
    addButton('Insert at position', () => runLinkedList('linked_list_insert_position'));
    addButton('Delete value', () => runLinkedList('linked_list_delete'));
    addButton('Search value', () => runLinkedList('linked_list_search'));
    renderLinkedList();
  } else if (structureKind === 'bst') {
    addField('Tree values', 'structure-values', treeValues.join(', '), true);
    addField('Value', 'structure-value', '25');
    addButton('Insert into tree', runBstInsert, true);
    addButton('Search tree', runBstSearch);
    renderTree();
  } else if (structureKind === 'tree-traversal') {
    addField('Tree values', 'structure-values', treeValues.join(', '), true);
    addButton('Preorder', () => runTreeTraversal('bst_preorder'));
    addButton('Inorder', () => runTreeTraversal('bst_inorder'), true);
    addButton('Postorder', () => runTreeTraversal('bst_postorder'));
    renderTree();
  } else {
    addButton('Run traversal', runGraph, true);
    renderGraph([]);
  }
  setStructureMessage('Ready. Choose an operation to begin.', 'Waiting');
}

function selectOperation(kind) {
  operationRunId += 1;
  structureKind = kind;
  operationCategory = document.querySelector(`.operation-tab[data-operation="${kind}"]`).dataset.category;
  document.querySelectorAll('.category-tab').forEach((button) => {
    const selected = button.dataset.category === operationCategory;
    button.classList.toggle('active', selected);
    button.setAttribute('aria-selected', String(selected));
  });
  document.querySelectorAll('.operation-tab').forEach((button) => { button.hidden = button.dataset.category !== operationCategory; });
  document.querySelectorAll('.operation-tab').forEach((button) => {
    const selected = button.dataset.operation === kind;
    button.classList.toggle('active', selected);
    button.setAttribute('aria-selected', String(selected));
  });
  const [title, kicker, description] = operationDetails[kind];
  document.getElementById('operation-title').textContent = title;
  document.getElementById('operation-kicker').textContent = kicker;
  document.getElementById('operation-description').textContent = description;
  const complexity = {
    stack: 'End operations · O(1)', queue: 'End operations · O(1)', 'binary-search': 'Halves active range · O(log n)',
    'linear-search': 'Sequential inspection · O(n)', 'bubble-sort': 'Adjacent comparisons · O(n²)',
    'selection-sort': 'Repeated minimum search · O(n²)', 'insertion-sort': 'Build sorted prefix · O(n²)',
    'merge-sort': 'Divide and merge · O(n log n)', 'quick-sort': 'Pivot partition · O(n log n) average',
    'linked-list': 'Insert at head · O(1), search · O(n)', bst: 'Tree path · O(h)',
    'graph-bfs': 'Queue traversal · O(V + E)', 'graph-dfs': 'Depth traversal · O(V + E)', 'tree-traversal': 'Visit each node · O(n)',
  };
  document.getElementById('complexity-badge').textContent = complexity[kind];
  renderOperationControls();
}

function selectOperationCategory(category) {
  operationCategory = category;
  document.querySelectorAll('.category-tab').forEach((button) => {
    const selected = button.dataset.category === category;
    button.classList.toggle('active', selected);
    button.setAttribute('aria-selected', String(selected));
  });
  document.querySelectorAll('.operation-tab').forEach((button) => { button.hidden = button.dataset.category !== category; });
  const first = document.querySelector(`.operation-tab[data-category="${category}"]`);
  if (first) selectOperation(first.dataset.operation);
}

async function runStackOperation(operation) {
  const runId = operationRunId;
  const value = Number(document.getElementById('structure-value').value);
  if (operation === 'stack_push' && !Number.isFinite(value)) return setStructureMessage('Enter a valid number to push.', 'Invalid input', 'warning');
  try {
    const result = await apiFetch('/api/data-structures/operation', { operation, values: stackValues, value });
    if (runId !== operationRunId) return;
    stackValues = result.stack;
    renderStack();
    const messages = { stack_push: `${result.value} is now on top of the stack.`, stack_pop: `${result.value} was removed from the top.`, stack_peek: `The top value is ${result.value}; the stack did not change.` };
    setStructureMessage(messages[operation], operation === 'stack_push' ? 'Pushed' : operation === 'stack_pop' ? 'Popped' : 'Peek', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runQueueOperation(operation) {
  const runId = operationRunId;
  const value = Number(document.getElementById('structure-value').value);
  if (operation === 'queue_enqueue' && !Number.isFinite(value)) return setStructureMessage('Enter a valid number to enqueue.', 'Invalid input', 'warning');
  try {
    const result = await apiFetch('/api/data-structures/operation', { operation, values: queueValues, value });
    if (runId !== operationRunId) return;
    queueValues = result.queue;
    renderQueue();
    const messages = { queue_enqueue: `${result.value} joined at the rear of the queue.`, queue_dequeue: `${result.value} left from the front of the queue.`, queue_front: `The front value is ${result.value}; the queue did not change.`, queue_rear: `The rear value is ${result.value}; the queue did not change.` };
    setStructureMessage(messages[operation], operation === 'queue_enqueue' ? 'Enqueued' : operation === 'queue_dequeue' ? 'Dequeued' : 'Inspected', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runBinarySearch() {
  const runId = operationRunId;
  try {
    const values = parseNumbers(document.getElementById('array-values').value);
    if (values.some((value, index) => index > 0 && values[index - 1] > value)) throw new Error('Binary search needs values in ascending order.');
    const target = Number(document.getElementById('array-target').value);
    if (!Number.isInteger(target)) throw new Error('Target must be a whole number.');
    const result = await apiFetch('/api/data-structures/operation', { operation: 'binary_search', values, value: target });
    if (runId !== operationRunId) return;
    document.getElementById('array-values').value = result.sortedArray.join(', ');
    for (const frame of result.trace) {
      if (runId !== operationRunId) return;
      renderArray(result.sortedArray, { low: frame.low, high: frame.high, mid: frame.mid, found: frame.comparison === 'equal' });
      const explanation = frame.comparison === 'equal' ? `${frame.midValue} matches ${target}. Target found at index ${frame.mid}.` : frame.comparison === 'lower' ? `${frame.midValue} is below ${target}. Discard the left section.` : `${frame.midValue} is above ${target}. Discard the right section.`;
      setStructureMessage(explanation, `Compare ${frame.midValue}`);
      await wait(playbackDelay());
      if (runId !== operationRunId) return;
    }
    if (!result.trace.length) renderArray(result.sortedArray);
    if (result.found) {
      renderArray(result.sortedArray, { low: result.index, high: result.index, mid: result.index, found: true });
      setStructureMessage(`Found ${target} at index ${result.index} after ${result.comparisons} comparisons.`, 'Found', 'success');
    } else {
      renderArray(result.sortedArray);
      setStructureMessage(`${target} is not in this list. Checked ${result.comparisons} middle value${result.comparisons === 1 ? '' : 's'}.`, 'Not found', 'warning');
    }
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runSort() {
  const operation = `${structureKind.replace('-', '_')}`;
  const runId = operationRunId;
  try {
    const values = parseNumbers(document.getElementById('array-values').value);
    const result = await apiFetch('/api/data-structures/operation', { operation, values });
    if (runId !== operationRunId) return;
    for (const frame of result.trace || []) {
      if (runId !== operationRunId) return;
      renderArray(frame.array, { pair: Number.isInteger(frame.leftIndex) ? [frame.leftIndex, frame.rightIndex] : undefined });
      const narration = structureKind === 'bubble-sort'
        ? `Compare ${frame.leftValue} and ${frame.rightValue}: ${frame.swapped ? 'swap the pair' : 'leave them in place'}.`
        : frame.label || `Reorder values around pivot ${frame.pivot}.`;
      setStructureMessage(narration, structureKind === 'bubble-sort' ? (frame.swapped ? 'Swap' : 'Compare') : frame.label || 'Reorder');
      await wait(playbackDelay());
    }
    if (runId !== operationRunId) return;
    document.getElementById('array-values').value = result.sortedArray.join(', ');
    renderArray(result.sortedArray, { sorted: true });
    setStructureMessage(`Sorted ${result.sortedArray.length} values after ${result.comparisons} comparisons.`, 'Sorted', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runLinearSearch() {
  const runId = operationRunId;
  try {
    const values = parseNumbers(document.getElementById('array-values').value);
    const target = Number(document.getElementById('array-target').value);
    if (!Number.isInteger(target)) throw new Error('Target must be a whole number.');
    const result = await apiFetch('/api/data-structures/operation', { operation: 'linear_search', values, value: target });
    for (const frame of result.trace) {
      if (runId !== operationRunId) return;
      renderArray(values, { mid: frame.index, found: frame.found });
      setStructureMessage(frame.found ? `${frame.value} matches ${target}.` : `Check ${frame.value}; it is not ${target}, so continue.`, `Check ${frame.value}`, frame.found ? 'success' : '');
      await wait(playbackDelay());
    }
    if (runId !== operationRunId) return;
    setStructureMessage(result.found ? `Found ${target} at index ${result.index} after ${result.comparisons} checks.` : `${target} is not in the list. Checked every value.`, result.found ? 'Found' : 'Not found', result.found ? 'success' : 'warning');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

function renderLinkedList(activeIndex = -1) {
  const stage = document.getElementById('structure-stage');
  stage.replaceChildren();
  const area = document.createElement('div');
  area.className = 'array-visual';
  const chain = document.createElement('div');
  chain.className = 'queue-frame linked-chain';
  linkedValues.forEach((value, index) => {
    const node = document.createElement('div');
    node.className = `queue-item${index === activeIndex ? ' current' : ''}`;
    node.textContent = value;
    chain.appendChild(node);
    if (index < linkedValues.length - 1) {
      const arrow = document.createElement('span');
      arrow.className = 'list-arrow';
      arrow.textContent = '→';
      chain.appendChild(arrow);
    }
  });
  const tail = document.createElement('span');
  tail.className = 'list-arrow';
  tail.textContent = 'NULL';
  chain.appendChild(tail);
  area.appendChild(chain);
  const caption = document.createElement('div');
  caption.className = 'structure-caption';
  caption.textContent = 'HEAD → first node';
  area.appendChild(caption);
  stage.appendChild(area);
}

async function runLinkedList(operation) {
  const runId = operationRunId;
  try {
    linkedValues = parseNumbers(document.getElementById('structure-values').value);
    const value = Number(document.getElementById('structure-value').value);
    if (!Number.isInteger(value)) throw new Error('Value must be a whole number.');
    if (operation === 'linked_list_search' || operation === 'linked_list_delete' || operation === 'linked_list_insert_position') {
      const visitLimit = operation === 'linked_list_insert_position' ? Math.min(linkedValues.length, Number(document.getElementById('structure-position').value)) : linkedValues.length;
      for (let index = 0; index < visitLimit; index += 1) {
        if (runId !== operationRunId) return;
        renderLinkedList(index);
        setStructureMessage(`Inspect node ${index + 1}: ${linkedValues[index]}.`, `Node ${index + 1}`);
        await wait(playbackDelay());
        if (operation !== 'linked_list_insert_position' && linkedValues[index] === value) break;
      }
    }
    const position = operation === 'linked_list_insert_position' ? Number(document.getElementById('structure-position').value) : undefined;
    const result = await apiFetch('/api/data-structures/operation', { operation, values: linkedValues, value, position });
    if (runId !== operationRunId) return;
    if (result.linkedList) linkedValues = result.linkedList;
    renderLinkedList(result.index ?? -1);
    document.getElementById('structure-values').value = linkedValues.join(', ');
    const message = operation === 'linked_list_search' ? (result.found ? `Found ${value} at node index ${result.index}.` : `${value} is not in this linked list.`) : `${result.operation.replaceAll('_', ' ')} completed for ${value}.`;
    setStructureMessage(message, result.found === false ? 'Not found' : 'Updated', result.found === false ? 'warning' : 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

function makeTree(values) {
  let root = null;
  values.forEach((value) => {
    if (!root) { root = { value, left: null, right: null }; return; }
    let node = root;
    while (true) {
      if (value === node.value) return;
      const side = value < node.value ? 'left' : 'right';
      if (!node[side]) { node[side] = { value, left: null, right: null }; break; }
      node = node[side];
    }
  });
  return root;
}

function renderTree(highlight = null, visited = []) {
  const stage = document.getElementById('structure-stage');
  stage.classList.add('tree-stage');
  stage.replaceChildren();
  const svgNS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNS, 'svg');
  svg.classList.add('tree-canvas');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', 'Binary search tree built from the displayed values');
  const root = makeTree(treeValues);
  const positions = new Map();
  const inorderNodes = [];
  let maxDepth = 0;
  function collectInorder(node, depth) {
    if (!node) return;
    collectInorder(node.left, depth + 1);
    inorderNodes.push({ node, depth });
    maxDepth = Math.max(maxDepth, depth);
    collectInorder(node.right, depth + 1);
  }
  collectInorder(root, 0);
  const canvasWidth = Math.max(560, inorderNodes.length * 84 + 60);
  const canvasHeight = Math.max(220, maxDepth * 82 + 90);
  svg.setAttribute('viewBox', `0 0 ${canvasWidth} ${canvasHeight}`);
  svg.setAttribute('width', String(canvasWidth));
  svg.setAttribute('height', String(canvasHeight));
  svg.style.width = `${canvasWidth}px`;
  svg.style.height = `${canvasHeight}px`;
  inorderNodes.forEach(({ node, depth }, index) => {
    positions.set(node.value, { x: ((index + 1) * canvasWidth) / (inorderNodes.length + 1), y: 44 + depth * 82 });
  });
  function drawEdges(node) {
    if (!node) return;
    for (const side of ['left', 'right']) {
      if (!node[side]) continue;
      const from = positions.get(node.value);
      const to = positions.get(node[side].value);
      const dx = to.x - from.x;
      const dy = to.y - from.y;
      const length = Math.hypot(dx, dy);
      const radius = 22;
      const line = document.createElementNS(svgNS, 'line');
      line.setAttribute('x1', from.x + (dx / length) * radius); line.setAttribute('y1', from.y + (dy / length) * radius);
      line.setAttribute('x2', to.x - (dx / length) * radius); line.setAttribute('y2', to.y - (dy / length) * radius);
      line.classList.add('tree-edge');
      svg.appendChild(line);
      drawEdges(node[side]);
    }
  }
  drawEdges(root);
  positions.forEach((point, value) => {
    const group = document.createElementNS(svgNS, 'g');
    group.classList.add('tree-node');
    const visitIndex = visited.indexOf(value);
    if (visitIndex !== -1) group.classList.add('visited');
    if (value === highlight) group.classList.add('current');
    const circle = document.createElementNS(svgNS, 'circle');
    circle.setAttribute('cx', point.x); circle.setAttribute('cy', point.y); circle.setAttribute('r', '22');
    const text = document.createElementNS(svgNS, 'text');
    text.setAttribute('x', point.x); text.setAttribute('y', point.y); text.textContent = value;
    group.append(circle, text); svg.appendChild(group);
    if (visitIndex !== -1) {
      const order = document.createElementNS(svgNS, 'text');
      order.classList.add('tree-visit-order');
      order.setAttribute('x', point.x + 18);
      order.setAttribute('y', point.y - 17);
      order.textContent = String(visitIndex + 1);
      group.appendChild(order);
    }
  });
  stage.appendChild(svg);
}

async function runBstInsert() {
  const runId = operationRunId;
  try {
    treeValues = parseNumbers(document.getElementById('structure-values').value);
    const value = Number(document.getElementById('structure-value').value);
    if (!Number.isInteger(value)) throw new Error('Value must be a whole number.');
    if (treeValues.includes(value)) throw new Error(`${value} is already in this tree.`);
    const result = await apiFetch('/api/data-structures/operation', { operation: 'bst_insert', values: treeValues, value });
    if (runId !== operationRunId) return;
    for (const frame of result.trace) {
      renderTree(frame.node);
      setStructureMessage(frame.direction === 'insert' ? `Insert ${value} at this branch.` : `Compare ${value} with ${frame.node}; go ${frame.direction}.`, `Visit ${frame.node}`);
      await wait(playbackDelay());
      if (runId !== operationRunId) return;
    }
    treeValues = [...treeValues, value];
    document.getElementById('structure-values').value = treeValues.join(', ');
    renderTree(value);
    setStructureMessage(`Inserted ${value}; comparisons follow the smaller-left, larger-right rule.`, 'Inserted', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runTreeTraversal(operation) {
  const runId = operationRunId;
  try {
    treeValues = parseNumbers(document.getElementById('structure-values').value);
    const result = await apiFetch('/api/data-structures/operation', { operation, values: treeValues });
    const visited = [];
    for (const [index, value] of result.result.entries()) {
      if (runId !== operationRunId) return;
      visited.push(value);
      renderTree(value, visited);
      setStructureMessage(`${operation.replace('bst_', '')} traversal: visit ${value} (${index + 1} of ${result.result.length}).`, `Visit ${index + 1}/${result.result.length}`);
      await wait(playbackDelay());
    }
    if (runId !== operationRunId) return;
    renderTree(null, visited);
    setStructureMessage(`Traversal order: ${result.result.join(' → ')}.`, 'Complete', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function runBstSearch() {
  const runId = operationRunId;
  try {
    treeValues = parseNumbers(document.getElementById('structure-values').value);
    const value = Number(document.getElementById('structure-value').value);
    const result = await apiFetch('/api/data-structures/operation', { operation: 'bst_search', values: treeValues, value });
    if (runId !== operationRunId) return;
    for (const frame of result.trace) {
      renderTree(frame.node);
      setStructureMessage(frame.direction === 'found' ? `Found ${value} at ${frame.node}.` : `At ${frame.node}: move ${frame.direction} toward ${value}.`, `Visit ${frame.node}`);
      await wait(playbackDelay());
      if (runId !== operationRunId) return;
    }
    renderTree(result.found ? value : null);
    setStructureMessage(result.found ? `${value} is in the tree.` : `${value} is not in the tree.`, result.found ? 'Found' : 'Not found', result.found ? 'success' : 'warning');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

function renderGraph(visited) {
  const stage = document.getElementById('structure-stage');
  stage.classList.remove('tree-stage');
  stage.replaceChildren();
  const svgNS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNS, 'svg');
  svg.setAttribute('viewBox', '0 0 680 300');
  svg.classList.add('graph-canvas');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', `Graph traversal visualization; visited order ${visited.join(', ') || 'not started'}`);
  const positions = { A: [140, 80], B: [340, 80], C: [140, 230], D: [500, 190] };
  [['A', 'B'], ['A', 'C'], ['B', 'D']].forEach(([from, to]) => {
    const line = document.createElementNS(svgNS, 'line');
    line.setAttribute('x1', positions[from][0]); line.setAttribute('y1', positions[from][1]);
    line.setAttribute('x2', positions[to][0]); line.setAttribute('y2', positions[to][1]);
    line.classList.add('graph-edge'); svg.appendChild(line);
  });
  Object.entries(positions).forEach(([name, [x, y]]) => {
    const group = document.createElementNS(svgNS, 'g');
    group.classList.add('graph-node');
    if (visited.includes(name)) group.classList.add('visited');
    if (visited.at(-1) === name) group.classList.add('current');
    const circle = document.createElementNS(svgNS, 'circle');
    circle.setAttribute('cx', x); circle.setAttribute('cy', y); circle.setAttribute('r', '25');
    const text = document.createElementNS(svgNS, 'text');
    text.setAttribute('x', x); text.setAttribute('y', y); text.textContent = name;
    group.append(circle, text); svg.appendChild(group);
    const visitIndex = visited.indexOf(name);
    if (visitIndex !== -1) {
      const order = document.createElementNS(svgNS, 'text');
      order.classList.add('graph-visit-order');
      order.setAttribute('x', x + 19);
      order.setAttribute('y', y - 18);
      order.textContent = String(visitIndex + 1);
      group.appendChild(order);
    }
  });
  stage.appendChild(svg);
}

async function runGraph() {
  const runId = operationRunId;
  try {
    const operation = structureKind === 'graph-bfs' ? 'graph_bfs' : 'graph_dfs';
    const result = await apiFetch('/api/data-structures/operation', { operation });
    for (const frame of result.trace) {
      if (runId !== operationRunId) return;
      renderGraph(frame.visited);
      setStructureMessage(`${structureKind === 'graph-bfs' ? 'BFS' : 'DFS'} visits vertex ${frame.vertex}.`, `Visit ${frame.vertex}`);
      await wait(playbackDelay());
    }
    if (runId !== operationRunId) return;
    setStructureMessage(`Traversal complete: ${result.result.join(' → ')}.`, 'Complete', 'success');
  } catch (error) { setStructureMessage(error.message, 'Could not run', 'warning'); }
}

async function validateChallenge() {
  const answer = document.getElementById('challenge-input').value.trim();
  const feedback = document.getElementById('challenge-output');
  document.getElementById('automata-input').value = answer;
  prepareAutomataView();
  if (!(await requestAutomataRun())) {
    feedback.textContent = document.getElementById('automata-message').textContent;
    feedback.style.color = '#a84f50';
    return;
  }
  const runId = automataRunId;
  await playAutomata();
  if (runId !== automataRunId || !automataRun) return;
  const accepted = automataRun.result.accepted;
  feedback.textContent = `${patternNames[machineKind]}: ${accepted ? 'accepted' : 'rejected'} the input “${answer || 'ε'}”.`;
  feedback.style.color = accepted ? '#27643b' : '#a84f31';
}

function switchDashboard(name) {
  document.querySelectorAll('.nav-button').forEach((button) => button.classList.toggle('active', button.dataset.dashboard === name));
  document.querySelectorAll('.dashboard-view').forEach((view) => {
    const selected = view.id === `${name}-dashboard`;
    view.hidden = !selected;
    view.classList.toggle('active', selected);
  });
  history.replaceState(null, '', `#${name}`);
  window.scrollTo({ top: 0, behavior: 'instant' });
}

function init() {
  document.querySelectorAll('.nav-button').forEach((button) => button.addEventListener('click', () => switchDashboard(button.dataset.dashboard)));
  document.getElementById('automata-kind').addEventListener('change', (event) => { updateMachine(event.target.value); });
  document.getElementById('compile-regex').addEventListener('click', () => updateMachine('regex'));
  document.getElementById('complete-automata').addEventListener('click', () => applyDfaOperation('/api/automata/complete', 'Complete DFA'));
  document.getElementById('complement-automata').addEventListener('click', () => applyDfaOperation('/api/automata/complement', 'Complement DFA'));
  document.getElementById('minimize-automata').addEventListener('click', () => applyDfaOperation('/api/automata/minimize', 'Minimal DFA'));
  document.getElementById('equivalence-automata').addEventListener('click', checkDfaEquivalence);
  document.getElementById('product-automata').addEventListener('click', buildDfaProduct);
  document.getElementById('parse-grammar').addEventListener('click', parseGrammarInput);
  document.getElementById('grammar-accept-example').addEventListener('click', () => { document.getElementById('grammar-input').value = grammarSpec?.examples.accept || ''; parseGrammarInput(); });
  document.getElementById('grammar-reject-example').addEventListener('click', () => { document.getElementById('grammar-input').value = grammarSpec?.examples.reject || ''; parseGrammarInput(); });
  document.getElementById('run-automata').addEventListener('click', playAutomata);
  document.getElementById('step-automata').addEventListener('click', stepAutomata);
  document.getElementById('convert-automata').addEventListener('click', convertAutomata);
  document.getElementById('reset-automata').addEventListener('click', prepareAutomataView);
  document.getElementById('automata-input').addEventListener('input', prepareAutomataView);
  document.getElementById('validate-challenge').addEventListener('click', validateChallenge);
  document.querySelectorAll('.operation-tab').forEach((button) => button.addEventListener('click', () => selectOperation(button.dataset.operation)));
  document.querySelectorAll('.category-tab').forEach((button) => button.addEventListener('click', () => selectOperationCategory(button.dataset.category)));
  const durationField = document.getElementById('animation-seconds');
  const savedDurationText = localStorage.getItem('cs-lab-animation-seconds');
  const savedDuration = Number(savedDurationText);
  if (savedDurationText !== null && Number.isFinite(savedDuration) && savedDuration >= 0.1 && savedDuration <= 3600) durationField.value = String(savedDuration);
  else if (savedDurationText !== null) {
    durationField.value = '0.7';
    localStorage.setItem('cs-lab-animation-seconds', '0.7');
  }
  durationField.addEventListener('change', () => {
    const duration = Number(durationField.value);
    if (!Number.isFinite(duration) || duration < 0.1 || duration > 3600) {
      durationField.value = '0.7';
      localStorage.setItem('cs-lab-animation-seconds', '0.7');
      setAutomataMessage('Step duration must be between 0.1 and 3600 seconds.');
      return;
    }
    localStorage.setItem('cs-lab-animation-seconds', String(duration));
  });
  durationField.addEventListener('input', () => {
    const duration = Number(durationField.value);
    if (Number.isFinite(duration) && duration >= 0.1 && duration <= 3600) localStorage.setItem('cs-lab-animation-seconds', String(duration));
  });
  selectOperation('stack');
  if (location.hash === '#structures') switchDashboard('structures');
  // Draw the default DFA immediately so the canvas is useful while the API loads
  // and stays visible if a browser temporarily cannot reach the API.
  machineSpec = makeMachine(document.getElementById('automata-kind').value);
  machineMode = 'finite';
  machineType = 'dfa';
  configureGraph();
  prepareAutomataView();
  updateMachine(document.getElementById('automata-kind').value);
}

init();
