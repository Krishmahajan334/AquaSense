// Core Constants
const PAD_SPACING = 28;
const PADDING = 48;

const WIRE_COLORS = [
  { name: 'VCC (Red)', hex: '#ff0055', label: 'VCC' },
  { name: 'GND (Blue)', hex: '#38bdf8', label: 'GND' },
  { name: 'Signal (Green)', hex: '#39ff14', label: 'SIG1' },
  { name: 'Signal (Yellow)', hex: '#facc15', label: 'SIG2' },
  { name: 'Jumper (Purple)', hex: '#bd00ff', label: 'JMP' },
];

// App State
let boardSize = { rows: 32, cols: 50 };
let isSolderSide = false;
let zoom = 1.0;
let panOffset = { x: 0, y: 0 };
let activeTool = 'select'; // 'select', 'wire', 'delete', 'place'
let placingComponent = null; // { type, rotation, props: {} }
let activeWireColor = '#ff0055';
let routingMode = 'H'; // 'H' or 'V' for orthogonal bend directions

let components = [];
let wires = [];
let selectedElement = null;
let selectedElements = [];

let hoveredPad = null;
let hoveredElement = null; // { type: 'wire'|'comp', id }
let tempWire = null; // { color, points: [] }

// Pan interaction states
let isPanning = false;
let panStart = { x: 0, y: 0 };

// DOM Element References
const svg = document.getElementById('pcb-svg');
const svgGroup = document.getElementById('svg-viewport-group');
const bgRect = document.getElementById('pcb-background');
const innerBorderRect = document.getElementById('pcb-inner-border');

const groupLabels = document.getElementById('group-labels');
const groupPads = document.getElementById('group-pads');
const groupWires = document.getElementById('group-wires');
const groupWirePreview = document.getElementById('group-wire-preview');
const groupComponents = document.getElementById('group-components');
const groupComponentPreview = document.getElementById('group-component-preview');
const groupSelection = document.getElementById('group-selection');

const solderSideBanner = document.getElementById('solder-side-banner');
const statusCoord = document.getElementById('status-coord');
const statusNet = document.getElementById('status-net');
const statusHelp = document.getElementById('status-help');

// Initialize App
window.addEventListener('load', () => {
  setupEventListeners();
  populateWireColorList();
  
  // Load sample circuit on start
  setTimeout(() => {
    const sampleProject = {
      boardSize: { rows: 18, cols: 25 },
      components: [
        { id: 'comp_1', type: 'ic', col: 11, row: 5, rotation: 0, label: 'U1', value: 'NE555', props: { pins: 8, label: 'U', value: 'NE555' } },
        { id: 'comp_2', type: 'led', col: 5, row: 3, rotation: 90, label: 'LED1', value: '', props: { color: '#ff0055', spacing: 2, label: 'LED' } },
        { id: 'comp_3', type: 'resistor', col: 5, row: 5, rotation: 90, label: 'R1', value: '470Ω', props: { value: '470Ω', spacing: 4, label: 'R' } },
        { id: 'comp_4', type: 'capacitor_electrolytic', col: 18, row: 5, rotation: 180, label: 'C1', value: '10µF', props: { value: '10µF', spacing: 2, label: 'C' } },
        { id: 'comp_5', type: 'header', col: 22, row: 12, rotation: 90, label: 'J1', value: '', props: { pins: 4, rows: 1, label: 'J' } }
      ],
      wires: [
        // LED anode connected to VCC (NE555 Pin 8)
        { id: 'wire_1', type: 'wire', color: '#ff0055', points: [{ col: 5, row: 3 }, { col: 11, row: 5 }] },
        // LED cathode connected to Resistor Pin 1
        { id: 'wire_2', type: 'wire', color: '#39ff14', points: [{ col: 5, row: 5 }, { col: 5, row: 5 }] },
        // Resistor Pin 2 connected to NE555 Pin 3
        { id: 'wire_3', type: 'wire', color: '#38bdf8', points: [{ col: 5, row: 9 }, { col: 9, row: 9 }, { col: 9, row: 7 }, { col: 11, row: 7 }] }
      ]
    };
    
    boardSize = sampleProject.boardSize;
    components = sampleProject.components;
    wires = sampleProject.wires;
    
    document.getElementById('grid-cols').value = boardSize.cols;
    document.getElementById('grid-rows').value = boardSize.rows;
    
    document.getElementById('loading-overlay').style.display = 'none';
    fitCanvasToScreen();
    updateRender();
  }, 600);
});

// Helper: Coordinate calculation
function getRowLabel(idx) {
  if (idx < 26) return String.fromCharCode(65 + idx); // A-Z
  if (idx < 52) return String.fromCharCode(97 + (idx - 26)); // a-z
  const first = String.fromCharCode(65 + Math.floor(idx / 26) - 2);
  const second = String.fromCharCode(65 + (idx % 26));
  return first + second;
}

function colToX(col, totalCols, isSolder) {
  if (isSolder) {
    return (totalCols - col) * PAD_SPACING + PADDING;
  }
  return (col - 1) * PAD_SPACING + PADDING;
}

function rowToY(rowIdx) {
  return rowIdx * PAD_SPACING + PADDING;
}

function xyToGrid(x, y, totalCols, totalRows, isSolder) {
  let col;
  if (isSolder) {
    col = totalCols - Math.round((x - PADDING) / PAD_SPACING);
  } else {
    col = Math.round((x - PADDING) / PAD_SPACING) + 1;
  }
  const row = Math.round((y - PADDING) / PAD_SPACING);
  
  const clampedCol = Math.max(1, Math.min(totalCols, col));
  const clampedRow = Math.max(0, Math.min(totalRows - 1, row));
  
  return { col: clampedCol, row: clampedRow };
}

function getOrthogonalPath(p1, p2, mode = 'H') {
  if (!p1 || !p2) return [];
  if (p1.col === p2.col && p1.row === p2.row) return [p1];
  if (p1.col === p2.col || p1.row === p2.row) return [p1, p2];
  
  if (mode === 'H') {
    return [p1, { col: p2.col, row: p1.row }, p2];
  } else {
    return [p1, { col: p1.col, row: p2.row }, p2];
  }
}

// Helper: Component pins offset calculations
function getComponentPins(type, col, row, rotation, props) {
  let offsets = [];
  
  if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode', 'led'].includes(type)) {
    const spacing = parseInt(props.spacing) || 3;
    offsets = [
      { dx: 0, dy: 0, name: '1' },
      { dx: spacing, dy: 0, name: '2' }
    ];
  } else if (type === 'ic') {
    const pins = parseInt(props.pins) || 8;
    const half = pins / 2;
    for (let i = 0; i < half; i++) offsets.push({ dx: 0, dy: i, name: `${i + 1}` });
    for (let i = 0; i < half; i++) offsets.push({ dx: 3, dy: half - 1 - i, name: `${half + 1 + i}` });
  } else if (type === 'transistor') {
    offsets = [
      { dx: 0, dy: 0, name: '1' },
      { dx: 1, dy: 0, name: '2' },
      { dx: 2, dy: 0, name: '3' }
    ];
  } else if (type === 'header') {
    const pins = parseInt(props.pins) || 4;
    const rows = parseInt(props.rows) || 1;
    for (let r = 0; r < rows; r++) {
      for (let p = 0; p < pins; p++) {
        offsets.push({ dx: p, dy: r, name: `${r * pins + p + 1}` });
      }
    }
  } else if (type === 'custom') {
    const pinsX = parseInt(props.pinsX) || 3;
    const pinsY = parseInt(props.pinsY) || 3;
    for (let y = 0; y < pinsY; y++) {
      for (let x = 0; x < pinsX; x++) {
        offsets.push({ dx: x, dy: y, name: `${y * pinsX + x + 1}` });
      }
    }
  }

  // Apply 2D grid rotation matrix
  return offsets.map(off => {
    let rx, ry;
    if (rotation === 0) { rx = off.dx; ry = off.dy; }
    else if (rotation === 90) { rx = -off.dy; ry = off.dx; }
    else if (rotation === 180) { rx = -off.dx; ry = -off.dy; }
    else { rx = off.dy; ry = -off.dx; }
    
    let pinName = off.name;
    if (props.pinNames && props.pinNames[off.name]) {
      pinName = props.pinNames[off.name];
    }
    
    return {
      col: col + rx,
      row: row + ry,
      name: pinName,
      defaultName: off.name
    };
  });
}

// Compute Netlist Connectivity
function getConnectedNet(startCol, startRow) {
  const startKey = `${startCol}-${startRow}`;
  const visitedCoords = new Set();
  const visitedWires = new Set();
  const visitedComps = new Set();
  
  if (!startCol || startRow === undefined) {
    return { coords: visitedCoords, wireIds: visitedWires, compIds: visitedComps };
  }

  const queue = [startKey];
  visitedCoords.add(startKey);

  while (queue.length > 0) {
    const current = queue.shift();
    const [ccol, crow] = current.split('-').map(Number);

    // Check all wires
    wires.forEach(wire => {
      if (visitedWires.has(wire.id)) return;
      const intersects = wire.points.some(p => p.col === ccol && p.row === crow);
      if (intersects) {
        visitedWires.add(wire.id);
        wire.points.forEach(p => {
          const key = `${p.col}-${p.row}`;
          if (!visitedCoords.has(key)) {
            visitedCoords.add(key);
            queue.push(key);
          }
        });
      }
    });

    // Check component pins
    components.forEach(comp => {
      if (visitedComps.has(comp.id)) return;
      const pins = getComponentPins(comp.type, comp.col, comp.row, comp.rotation, comp.props);
      const connects = pins.some(p => p.col === ccol && p.row === crow);
      if (connects) {
        visitedComps.add(comp.id);
      }
    });
  }

  return { coords: visitedCoords, wireIds: visitedWires, compIds: visitedComps };
}

// DOM Helper: Creating SVG elements
function createSVG(tag, attrs = {}) {
  const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (let key in attrs) {
    el.setAttribute(key, attrs[key]);
  }
  return el;
}

// Populate Wire Color picker
function populateWireColorList() {
  const container = document.getElementById('wire-color-list');
  container.innerHTML = '';
  WIRE_COLORS.forEach(color => {
    const opt = document.createElement('div');
    opt.className = `layer-option ${activeWireColor === color.hex ? 'active' : ''}`;
    opt.innerHTML = `
      <div class="layer-info">
        <span class="color-dot" style="background-color: ${color.hex}"></span>
        <span>${color.name}</span>
      </div>
    `;
    opt.addEventListener('click', () => {
      activeWireColor = color.hex;
      document.querySelectorAll('.layer-option').forEach(el => el.classList.remove('active'));
      opt.classList.add('active');
    });
    container.appendChild(opt);
  });
}

// Setup Event Listeners
function setupEventListeners() {
  // Dimension listeners
  document.getElementById('grid-cols').addEventListener('change', (e) => {
    boardSize.cols = Math.max(5, Math.min(100, parseInt(e.target.value) || 50));
    updateRender();
  });
  document.getElementById('grid-rows').addEventListener('change', (e) => {
    boardSize.rows = Math.max(5, Math.min(100, parseInt(e.target.value) || 32));
    updateRender();
  });

  // View modes
  document.getElementById('btn-view-front').addEventListener('click', () => {
    isSolderSide = false;
    document.getElementById('btn-view-front').classList.add('btn-active');
    document.getElementById('btn-view-back').classList.remove('btn-active');
    solderSideBanner.style.display = 'none';
    updateRender();
  });
  document.getElementById('btn-view-back').addEventListener('click', () => {
    isSolderSide = true;
    document.getElementById('btn-view-back').classList.add('btn-active');
    document.getElementById('btn-view-front').classList.remove('btn-active');
    solderSideBanner.style.display = 'flex';
    updateRender();
  });

  // Zoom Buttons
  document.getElementById('btn-zoom-in').addEventListener('click', () => adjustZoom(1.2));
  document.getElementById('btn-zoom-out').addEventListener('click', () => adjustZoom(1 / 1.2));
  document.getElementById('btn-zoom-fit').addEventListener('click', () => fitCanvasToScreen());

  // Action Buttons
  document.getElementById('btn-clear').addEventListener('click', clearBoard);
  document.getElementById('btn-save').addEventListener('click', saveProjectJSON);
  
  const fileInput = document.getElementById('file-load-project');
  document.getElementById('btn-load').addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', loadProjectJSON);

  document.getElementById('btn-export-png').addEventListener('click', exportPNG);

  // Tool Selection Buttons
  const tools = ['select', 'wire', 'delete'];
  tools.forEach(tool => {
    document.getElementById(`tool-${tool}`).addEventListener('click', () => {
      activeTool = tool;
      placingComponent = null;
      document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
      document.getElementById(`tool-${tool}`).classList.add('active');
      document.getElementById('section-place-properties').style.display = 'none';
      document.getElementById('section-wire-settings').style.display = (tool === 'wire') ? 'block' : 'none';
      document.querySelectorAll('.component-card').forEach(c => c.classList.remove('active'));
      
      if (tool !== 'select') {
        setSelectedElement(null);
      }
      if (tempWire) {
        tempWire = null;
      }
      updateStatusBarHelp();
      updateRender();
    });
  });

  document.getElementById('tool-rotate').addEventListener('click', rotateActive);

  // Component Cards Selection
  document.querySelectorAll('.component-card').forEach(card => {
    card.addEventListener('click', () => {
      const type = card.getAttribute('data-type');
      activeTool = 'place';
      setSelectedElement(null);
      
      document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
      document.querySelectorAll('.component-card').forEach(c => c.classList.remove('active'));
      card.classList.add('active');
      
      // Setup placing defaults
      let props = { value: '', label: '' };
      if (type === 'resistor') props = { value: '10kΩ', spacing: 4, label: 'R' };
      else if (type === 'capacitor_electrolytic') props = { value: '10µF', spacing: 2, label: 'C' };
      else if (type === 'capacitor_ceramic') props = { value: '100nF', spacing: 2, label: 'C' };
      else if (type === 'led') props = { color: '#ff0055', spacing: 2, label: 'LED' };
      else if (type === 'diode') props = { value: '1N4148', spacing: 3, label: 'D' };
      else if (type === 'ic') props = { pins: 8, label: 'U', value: 'NE555' };
      else if (type === 'transistor') props = { value: '2N2222', type: 'TO-92', label: 'Q' };
      else if (type === 'header') props = { pins: 4, rows: 1, label: 'J' };
      else if (type === 'custom') props = { pinsX: 3, pinsY: 3, label: 'MOD', value: 'Custom' };

      placingComponent = { type, rotation: 0, props };
      
      // Update sidebar visual properties fields
      showPlacingProperties(type);
      updateStatusBarHelp();
      updateRender();
    });
  });

  // Placing Property Inputs listeners
  document.getElementById('prop-place-label').addEventListener('input', (e) => {
    if (placingComponent) placingComponent.props.label = e.target.value;
  });
  document.getElementById('prop-place-value').addEventListener('input', (e) => {
    if (placingComponent) {
      placingComponent.props.value = e.target.value;
      updateRender();
    }
  });
  document.getElementById('prop-place-spacing').addEventListener('input', (e) => {
    if (placingComponent) {
      placingComponent.props.spacing = parseInt(e.target.value);
      document.getElementById('lbl-place-spacing').innerText = `Pad Spacing: ${e.target.value} holes`;
      updateRender();
    }
  });
  document.getElementById('prop-place-color').addEventListener('change', (e) => {
    if (placingComponent) {
      placingComponent.props.color = e.target.value;
      updateRender();
    }
  });
  document.getElementById('prop-place-pins').addEventListener('change', (e) => {
    if (placingComponent) {
      placingComponent.props.pins = parseInt(e.target.value);
      updateRender();
    }
  });
  document.getElementById('prop-place-header-pins').addEventListener('input', (e) => {
    if (placingComponent) {
      placingComponent.props.pins = parseInt(e.target.value);
      document.getElementById('lbl-place-header-pins').innerText = `Pins: ${e.target.value}`;
      updateRender();
    }
  });
  document.getElementById('prop-place-header-rows').addEventListener('change', (e) => {
    if (placingComponent) {
      placingComponent.props.rows = parseInt(e.target.value);
      updateRender();
    }
  });
  document.getElementById('prop-place-custom-x').addEventListener('input', (e) => {
    if (placingComponent) {
      placingComponent.props.pinsX = parseInt(e.target.value);
      document.getElementById('lbl-place-custom-x').innerText = `Width (Cols): ${e.target.value}`;
      updateRender();
    }
  });
  document.getElementById('prop-place-custom-y').addEventListener('input', (e) => {
    if (placingComponent) {
      placingComponent.props.pinsY = parseInt(e.target.value);
      document.getElementById('lbl-place-custom-y').innerText = `Height (Rows): ${e.target.value}`;
      updateRender();
    }
  });

  // SVG Mouse handlers
  svg.addEventListener('mousedown', handleSvgMouseDown);
  svg.addEventListener('mousemove', handleSvgMouseMove);
  window.addEventListener('mouseup', handleSvgMouseUp);
  svg.addEventListener('wheel', handleSvgWheel, { passive: false });
  svg.addEventListener('contextmenu', handleSvgContextMenu);
  svg.addEventListener('dblclick', handleSvgDoubleClick);

  // Inspector Delete button
  document.getElementById('btn-inspector-delete').addEventListener('click', () => {
    if (selectedElements.length > 0) {
      deleteSelectedElements();
    }
  });

  // Global Keys
  window.addEventListener('keydown', handleGlobalKeyDown);
}

// Toggle sidebar properties sections
function showPlacingProperties(type) {
  document.getElementById('section-place-properties').style.display = 'block';
  document.getElementById('section-wire-settings').style.display = 'none';

  // Set values
  document.getElementById('prop-place-label').value = placingComponent.props.label || '';
  document.getElementById('prop-place-value').value = placingComponent.props.value || '';
  
  // Hide all dynamic parts first
  document.getElementById('ctrl-place-value').style.display = 'block';
  document.getElementById('ctrl-place-spacing').style.display = 'none';
  document.getElementById('ctrl-place-color').style.display = 'none';
  document.getElementById('ctrl-place-pins').style.display = 'none';
  document.getElementById('ctrl-place-header').style.display = 'none';
  document.getElementById('ctrl-place-custom').style.display = 'none';
  
  document.getElementById('tool-rotate').removeAttribute('disabled');
  document.getElementById('tool-rotate').style.opacity = '1';

  if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode'].includes(type)) {
    document.getElementById('ctrl-place-spacing').style.display = 'block';
    const val = placingComponent.props.spacing || 3;
    document.getElementById('prop-place-spacing').value = val;
    document.getElementById('lbl-place-spacing').innerText = `Pad Spacing: ${val} holes`;
  } else if (type === 'led') {
    document.getElementById('ctrl-place-spacing').style.display = 'block';
    document.getElementById('ctrl-place-color').style.display = 'block';
    document.getElementById('ctrl-place-value').style.display = 'none';
    const val = placingComponent.props.spacing || 2;
    document.getElementById('prop-place-spacing').value = val;
    document.getElementById('lbl-place-spacing').innerText = `Pad Spacing: ${val} holes`;
  } else if (type === 'ic') {
    document.getElementById('ctrl-place-pins').style.display = 'block';
  } else if (type === 'header') {
    document.getElementById('ctrl-place-value').style.display = 'none';
    document.getElementById('ctrl-place-header').style.display = 'block';
    const p = placingComponent.props.pins || 4;
    document.getElementById('prop-place-header-pins').value = p;
    document.getElementById('lbl-place-header-pins').innerText = `Pins: ${p}`;
  } else if (type === 'custom') {
    document.getElementById('ctrl-place-custom').style.display = 'block';
    const px = placingComponent.props.pinsX || 3;
    const py = placingComponent.props.pinsY || 3;
    document.getElementById('prop-place-custom-x').value = px;
    document.getElementById('prop-place-custom-y').value = py;
    document.getElementById('lbl-place-custom-x').innerText = `Width (Cols): ${px}`;
    document.getElementById('lbl-place-custom-y').innerText = `Height (Rows): ${py}`;
  }
}

// Convert client pixel position to local SVG coordinates
function getSvgLocalCoords(clientX, clientY) {
  const rect = svg.getBoundingClientRect();
  const x = (clientX - rect.left - panOffset.x) / zoom;
  const y = (clientY - rect.top - panOffset.y) / zoom;
  return { x, y };
}

// Pan & Zoom
function adjustZoom(factor) {
  const prevZoom = zoom;
  zoom = factor === 0 ? 1.0 : zoom * factor;
  zoom = Math.max(0.15, Math.min(4.0, zoom));
  
  if (factor === 0) {
    fitCanvasToScreen();
    return;
  }
  
  // Center zoom on canvas container center
  const container = document.getElementById('canvas-container');
  const cx = container.clientWidth / 2;
  const cy = container.clientHeight / 2;
  
  panOffset.x = cx - (cx - panOffset.x) * (zoom / prevZoom);
  panOffset.y = cy - (cy - panOffset.y) * (zoom / prevZoom);
  
  updateViewportTransform();
}

function fitCanvasToScreen() {
  const container = document.getElementById('canvas-container');
  const boardWidth = boardSize.cols * PAD_SPACING + PADDING * 2;
  const boardHeight = boardSize.rows * PAD_SPACING + PADDING * 2;
  
  const containerW = container.clientWidth;
  const containerH = container.clientHeight;
  
  zoom = Math.max(0.2, Math.min(2.0, Math.min((containerW - 80) / boardWidth, (containerH - 80) / boardHeight)));
  
  panOffset.x = (containerW - boardWidth * zoom) / 2;
  panOffset.y = (containerH - boardHeight * zoom) / 2;
  
  updateViewportTransform();
}

function updateViewportTransform() {
  svgGroup.setAttribute('transform', `translate(${panOffset.x}, ${panOffset.y}) scale(${zoom})`);
}

// Mouse events handling
function handleSvgMouseDown(e) {
  // Middle click, right click drag, or spacebar/Shift+click triggers panning
  if (e.button === 1 || e.button === 2 || (e.button === 0 && e.shiftKey)) {
    isPanning = true;
    panStart.x = e.clientX - panOffset.x;
    panStart.y = e.clientY - panOffset.y;
    e.preventDefault();
    return;
  }

  if (e.button !== 0) return; // Ignore non-left click for designer operations

  const { x, y } = getSvgLocalCoords(e.clientX, e.clientY);
  const gridPos = xyToGrid(x, y, boardSize.cols, boardSize.rows, isSolderSide);

  // 1. Place component
  if (activeTool === 'place' && placingComponent) {
    const pins = getComponentPins(placingComponent.type, gridPos.col, gridPos.row, placingComponent.rotation, placingComponent.props);
    const outOfBounds = pins.some(p => p.col < 1 || p.col > boardSize.cols || p.row < 0 || p.row >= boardSize.rows);
    if (outOfBounds) return;

    const labelPrefix = placingComponent.props.label || 'U';
    const typeCount = components.filter(c => c.type === placingComponent.type).length + 1;
    
    const newComp = {
      id: `comp_${Date.now()}`,
      type: placingComponent.type,
      col: gridPos.col,
      row: gridPos.row,
      rotation: placingComponent.rotation,
      label: `${labelPrefix}${typeCount}`,
      value: placingComponent.props.value || '',
      props: { ...placingComponent.props }
    };

    components.push(newComp);
    
    if (!e.shiftKey) {
      activeTool = 'select';
      placingComponent = null;
      document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
      document.getElementById('tool-select').classList.add('active');
      document.getElementById('section-place-properties').style.display = 'none';
      document.querySelectorAll('.component-card').forEach(c => c.classList.remove('active'));
    }
    
    updateBOM();
    updateRender();
    return;
  }

  // 2. Route Wire
  if (activeTool === 'wire') {
    if (!tempWire) {
      // Start wire
      tempWire = {
        color: activeWireColor,
        points: [gridPos]
      };
    } else {
      const lastPt = tempWire.points[tempWire.points.length - 1];
      
      // Clicked same pad -> complete
      if (lastPt.col === gridPos.col && lastPt.row === gridPos.row) {
        completeTempWire();
        return;
      }
      
      // Calculate orthogonal path
      const path = getOrthogonalPath(lastPt, gridPos, routingMode);
      
      // Push intermediate points (slice off first point which is a duplicate of lastPt)
      tempWire.points = [...tempWire.points, ...path.slice(1)];
    }
    updateRender();
    return;
  }

  // 3. Selection Clear (If background clicked, clear inspector)
  if (activeTool === 'select') {
    if (e.target.id === 'pcb-background' || e.target.tagName === 'svg') {
      setSelectedElements([]);
      updateRender();
    }
  }
}

function handleSvgMouseMove(e) {
  const { x, y } = getSvgLocalCoords(e.clientX, e.clientY);
  const gridPos = xyToGrid(x, y, boardSize.cols, boardSize.rows, isSolderSide);
  
  hoveredPad = gridPos;
  statusCoord.innerText = `${getRowLabel(gridPos.row)}-${gridPos.col}`;

  // Update Net Status
  const net = getConnectedNet(gridPos.col, gridPos.row);
  if (net.coords.size > 1) {
    statusNet.innerText = `NET_${gridPos.col}_${gridPos.row} (${net.coords.size} nodes)`;
    statusNet.style.color = 'var(--accent-cyan)';
  } else {
    statusNet.innerText = 'DISCONNECTED';
    statusNet.style.color = 'var(--text-muted)';
  }

  if (isPanning) {
    panOffset.x = e.clientX - panStart.x;
    panOffset.y = e.clientY - panStart.y;
    updateViewportTransform();
    return;
  }

  // Render previews based on mouse movement
  if (activeTool === 'place' || activeTool === 'wire') {
    updateRender();
  }
}

function handleSvgMouseUp() {
  isPanning = false;
}

function handleSvgWheel(e) {
  e.preventDefault();
  const factor = e.deltaY < 0 ? 1.1 : 1 / 1.1;
  adjustZoom(factor);
}

function handleSvgContextMenu(e) {
  e.preventDefault();
  if (tempWire) {
    tempWire = null;
    updateRender();
  } else if (placingComponent) {
    placingComponent = null;
    activeTool = 'select';
    document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById('tool-select').classList.add('active');
    document.getElementById('section-place-properties').style.display = 'none';
    document.querySelectorAll('.component-card').forEach(c => c.classList.remove('active'));
    updateRender();
  } else if (selectedElements.length > 0) {
    setSelectedElements([]);
    updateRender();
  }
}

function handleSvgDoubleClick() {
  if (activeTool === 'wire' && tempWire) {
    completeTempWire();
  }
}

function completeTempWire() {
  if (tempWire && tempWire.points.length > 1) {
    // Filter out immediate back-to-back duplicate points
    const cleanPoints = tempWire.points.filter((pt, index, self) => {
      if (index === 0) return true;
      return pt.col !== self[index - 1].col || pt.row !== self[index - 1].row;
    });

    if (cleanPoints.length > 1) {
      const newWire = {
        id: `wire_${Date.now()}`,
        type: 'wire',
        color: tempWire.color,
        points: cleanPoints
      };
      wires.push(newWire);
    }
  }
  tempWire = null;
  updateRender();
}

// Global Keys Listener
function handleGlobalKeyDown(e) {
  if (e.key.toLowerCase() === 'r') {
    rotateActive();
  } else if (e.key === 'Escape') {
    tempWire = null;
    placingComponent = null;
    setSelectedElements([]);
    activeTool = 'select';
    document.querySelectorAll('.tool-btn').forEach(btn => btn.classList.remove('active'));
    document.getElementById('tool-select').classList.add('active');
    document.getElementById('section-place-properties').style.display = 'none';
    document.querySelectorAll('.component-card').forEach(c => c.classList.remove('active'));
    updateStatusBarHelp();
    updateRender();
  } else if (e.key === 'Backspace' || e.key === 'Delete') {
    if (selectedElements.length > 0) {
      deleteSelectedElements();
    }
  } else if (e.key.toLowerCase() === 'x') {
    // Toggle orthogonal bend preview direction
    routingMode = routingMode === 'H' ? 'V' : 'H';
    updateRender();
  }
}

function rotateActive() {
  if (placingComponent) {
    placingComponent.rotation = (placingComponent.rotation + 90) % 360;
    updateRender();
  } else if (selectedElements.length > 0) {
    selectedElements.forEach(el => {
      if (el.type !== 'wire') {
        el.rotation = (el.rotation + 90) % 360;
      }
    });
    if (selectedElements.length === 1 && selectedElement && selectedElement.type !== 'wire') {
      [0, 90, 180, 270].forEach(r => {
        const btn = document.getElementById(`rot-btn-${r}`);
        if (btn) {
          if (r === selectedElement.rotation) btn.classList.add('btn-active');
          else btn.classList.remove('btn-active');
        }
      });
    }
    updateRender();
  }
}

function deleteElement(id) {
  components = components.filter(c => c.id !== id);
  wires = wires.filter(w => w.id !== id);
  setSelectedElements([]);
  updateBOM();
  updateRender();
}

function deleteSelectedElements() {
  const idsToDelete = new Set(selectedElements.map(el => el.id));
  components = components.filter(c => !idsToDelete.has(c.id));
  wires = wires.filter(w => !idsToDelete.has(w.id));
  setSelectedElements([]);
  updateBOM();
  updateRender();
}

function setSelectedElement(el) {
  setSelectedElements(el ? [el] : []);
}

function setSelectedElements(elements) {
  selectedElements = elements;
  selectedElement = elements.length === 1 ? elements[0] : null;
  const inspector = document.getElementById('section-inspector');
  const content = document.getElementById('inspector-content');
  
  document.getElementById('tool-rotate').setAttribute('disabled', 'true');
  document.getElementById('tool-rotate').style.opacity = '0.4';

  if (selectedElements.length === 0) {
    inspector.style.display = 'none';
    return;
  }

  inspector.style.display = 'block';

  if (selectedElements.length > 1) {
    const compCount = selectedElements.filter(el => el.type !== 'wire').length;
    const wireCount = selectedElements.filter(el => el.type === 'wire').length;
    
    content.innerHTML = `
      <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;"><strong>Multi-Selection Active</strong></div>
      <div style="font-size: 11px; color: var(--text-muted); margin-bottom: 12px;">Selected: ${compCount} components, ${wireCount} wires</div>
      
      ${wireCount > 0 ? `
        <div class="form-control">
          <label>Batch Wire Color</label>
          <select id="ins-batch-wire-color" class="select-input">
            <option value="" disabled selected>Select color...</option>
            ${WIRE_COLORS.map(c => `<option value="${c.hex}">${c.name}</option>`).join('')}
          </select>
        </div>
      ` : ''}
    `;

    if (wireCount > 0) {
      document.getElementById('ins-batch-wire-color').addEventListener('change', (e) => {
        selectedElements.forEach(el => {
          if (el.type === 'wire') el.color = e.target.value;
        });
        updateRender();
      });
    }

    if (compCount > 0) {
      document.getElementById('tool-rotate').removeAttribute('disabled');
      document.getElementById('tool-rotate').style.opacity = '1';
    }
  } else {
    // Single component selected
    const el = selectedElements[0];
    if (el.type === 'wire') {
      content.innerHTML = `
        <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;"><strong>Wire connection</strong></div>
        <div class="form-control">
          <label>Wire Color</label>
          <select id="ins-wire-color" class="select-input">
            ${WIRE_COLORS.map(c => `<option value="${c.hex}" ${el.color === c.hex ? 'selected' : ''}>${c.name}</option>`).join('')}
          </select>
        </div>
        <div style="font-size: 11px; color: var(--text-muted)">Connects ${el.points.length} nodes.</div>
      `;

      document.getElementById('ins-wire-color').addEventListener('change', (e) => {
        el.color = e.target.value;
        updateRender();
      });
    } else {
      document.getElementById('tool-rotate').removeAttribute('disabled');
      document.getElementById('tool-rotate').style.opacity = '1';

      let valField = '';
      if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode', 'transistor', 'ic', 'custom'].includes(el.type)) {
        valField = `
          <div class="form-control">
            <label>Component Value / Name</label>
            <input type="text" id="ins-comp-value" class="text-input" value="${el.value || ''}">
          </div>
        `;
      }

      let extraFields = '';
      if (el.type === 'custom') {
        extraFields = `
          <div class="form-control">
            <label id="ins-lbl-custom-x">Width (Cols): ${el.props.pinsX || 3}</label>
            <input type="range" id="ins-prop-custom-x" min="1" max="15" value="${el.props.pinsX || 3}" style="width: 100%; accent-color: var(--accent-cyan);">
          </div>
          <div class="form-control">
            <label id="ins-lbl-custom-y">Height (Rows): ${el.props.pinsY || 3}</label>
            <input type="range" id="ins-prop-custom-y" min="1" max="15" value="${el.props.pinsY || 3}" style="width: 100%; accent-color: var(--accent-cyan);">
          </div>
        `;
      } else if (el.type === 'header') {
        extraFields = `
          <div class="form-control">
            <label id="ins-lbl-header-pins">Pins: ${el.props.pins || 4}</label>
            <input type="range" id="ins-prop-header-pins" min="1" max="40" value="${el.props.pins || 4}" style="width: 100%; accent-color: var(--accent-cyan);">
          </div>
          <div class="form-control">
            <label>Rows</label>
            <select id="ins-prop-header-rows" class="select-input">
              <option value="1" ${(el.props.rows || 1) === 1 ? 'selected' : ''}>1 Row (Single)</option>
              <option value="2" ${(el.props.rows || 1) === 2 ? 'selected' : ''}>2 Rows (Double)</option>
            </select>
          </div>
        `;
      } else if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode', 'led'].includes(el.type)) {
        extraFields = `
          <div class="form-control">
            <label id="ins-lbl-spacing">Pad Spacing: ${el.props.spacing || 3} holes</label>
            <input type="range" id="ins-prop-spacing" min="1" max="15" value="${el.props.spacing || 3}" style="width: 100%; accent-color: var(--accent-cyan);">
          </div>
        `;
      } else if (el.type === 'ic') {
        extraFields = `
          <div class="form-control">
            <label>Pins</label>
            <select id="ins-prop-pins" class="select-input">
              ${[4, 8, 14, 16, 20, 28, 40].map(p => `
                <option value="${p}" ${(el.props.pins || 8) === p ? 'selected' : ''}>${p} Pins (DIP-${p})</option>
              `).join('')}
            </select>
          </div>
        `;
      }

      // Add pin names editor field
      let pinFields = '';
      const componentPins = getComponentPins(el.type, el.col, el.row, el.rotation, el.props);
      if (componentPins.length > 0) {
        pinFields = `
          <div class="form-control" style="margin-top: 12px; border-top: 1px solid var(--border-color); padding-top: 12px;">
            <label><strong>Edit Pin Names</strong></label>
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 6px; max-height: 120px; overflow-y: auto; padding-right: 4px; margin-top: 6px;">
              ${componentPins.map((pin) => `
                <div style="display: flex; flex-direction: column; gap: 2px;">
                  <span style="font-size: 9px; color: var(--text-muted);">Pin ${pin.defaultName}</span>
                  <input type="text" class="text-input ins-pin-input" data-pin-key="${pin.defaultName}" value="${pin.name}" style="padding: 4px 8px; font-size: 11px;">
                </div>
              `).join('')}
            </div>
          </div>
        `;
      }

      content.innerHTML = `
        <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 8px;">
          <strong>Type:</strong> ${el.type.toUpperCase().replace('_', ' ')}
        </div>
        
        <div class="form-control">
          <label>Ref Label</label>
          <input type="text" id="ins-comp-label" class="text-input" value="${el.label || ''}">
        </div>

        ${valField}
        ${extraFields}
        ${pinFields}

        <div class="form-control" style="margin-top: 12px;">
          <label>Rotation</label>
          <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px;">
            ${[0, 90, 180, 270].map(r => `
              <button id="rot-btn-${r}" class="btn ${el.rotation === r ? 'btn-active' : ''}" style="padding: 4px; font-size: 10px; display: flex; justify-content: center;">
                ${r}°
              </button>
            `).join('')}
          </div>
        </div>
        
        <div style="font-size: 11px; color: var(--text-muted); margin-top: 8px;">
          Position: Col ${el.col}, Row ${el.row}
        </div>
      `;

      // Listeners for inspector inputs
      document.getElementById('ins-comp-label').addEventListener('input', (e) => {
        el.label = e.target.value;
        updateBOM();
        updateRender();
      });
      
      const valInput = document.getElementById('ins-comp-value');
      if (valInput) {
        valInput.addEventListener('input', (e) => {
          el.value = e.target.value;
          updateBOM();
          updateRender();
        });
      }

      document.querySelectorAll('.ins-pin-input').forEach(input => {
        input.addEventListener('input', (e) => {
          const pinKey = e.target.getAttribute('data-pin-key');
          if (!el.props.pinNames) el.props.pinNames = {};
          el.props.pinNames[pinKey] = e.target.value;
          updateRender();
        });
      });

      if (el.type === 'custom') {
        document.getElementById('ins-prop-custom-x').addEventListener('input', (e) => {
          el.props.pinsX = parseInt(e.target.value);
          document.getElementById('ins-lbl-custom-x').innerText = `Width (Cols): ${e.target.value}`;
          updateBOM();
          updateRender();
        });
        document.getElementById('ins-prop-custom-y').addEventListener('input', (e) => {
          el.props.pinsY = parseInt(e.target.value);
          document.getElementById('ins-lbl-custom-y').innerText = `Height (Rows): ${e.target.value}`;
          updateBOM();
          updateRender();
        });
      } else if (el.type === 'header') {
        document.getElementById('ins-prop-header-pins').addEventListener('input', (e) => {
          el.props.pins = parseInt(e.target.value);
          document.getElementById('ins-lbl-header-pins').innerText = `Pins: ${e.target.value}`;
          updateBOM();
          updateRender();
        });
        document.getElementById('ins-prop-header-rows').addEventListener('change', (e) => {
          el.props.rows = parseInt(e.target.value);
          updateBOM();
          updateRender();
        });
      } else if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode', 'led'].includes(el.type)) {
        document.getElementById('ins-prop-spacing').addEventListener('input', (e) => {
          el.props.spacing = parseInt(e.target.value);
          document.getElementById('ins-lbl-spacing').innerText = `Pad Spacing: ${e.target.value} holes`;
          updateBOM();
          updateRender();
        });
      } else if (el.type === 'ic') {
        document.getElementById('ins-prop-pins').addEventListener('change', (e) => {
          el.props.pins = parseInt(e.target.value);
          updateBOM();
          updateRender();
        });
      }

      [0, 90, 180, 270].forEach(r => {
        document.getElementById(`rot-btn-${r}`).addEventListener('click', () => {
          el.rotation = r;
          [0, 90, 180, 270].forEach(rot => {
            document.getElementById(`rot-btn-${rot}`).classList.remove('btn-active');
          });
          document.getElementById(`rot-btn-${r}`).classList.add('btn-active');
          updateRender();
        });
      });
    }
  }
}

// Reset / Clear Board
function clearBoard() {
  if (confirm("Are you sure you want to clear the entire circuit board? This cannot be undone.")) {
    components = [];
    wires = [];
    setSelectedElement(null);
    updateBOM();
    updateRender();
  }
}

// JSON Project Save
function saveProjectJSON() {
  const dataStr = JSON.stringify({ boardSize, components, wires }, null, 2);
  const blob = new Blob([dataStr], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  
  const link = document.createElement('a');
  link.href = url;
  link.download = `zeropcb_${boardSize.cols}x${boardSize.rows}_project.json`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

// JSON Project Load
function loadProjectJSON(e) {
  const file = e.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = (event) => {
    try {
      const data = JSON.parse(event.target.result);
      if (data.boardSize && Array.isArray(data.components) && Array.isArray(data.wires)) {
        boardSize = data.boardSize;
        components = data.components;
        wires = data.wires;
        
        document.getElementById('grid-cols').value = boardSize.cols;
        document.getElementById('grid-rows').value = boardSize.rows;
        
        setSelectedElement(null);
        fitCanvasToScreen();
        updateBOM();
        updateRender();
      } else {
        alert("Invalid project file schema. Ensure it contains boardSize, components, and wires.");
      }
    } catch (err) {
      alert("Failed to parse project file. Confirm it is a valid JSON.");
    }
  };
  reader.readAsText(file);
  e.target.value = ''; // Clear file input
}

// Clean Standalone SVG elements generator for exports
function generateCleanSVGElement() {
  const clone = svg.cloneNode(true);
  
  // Reset pan/zoom viewport group transform
  const mainG = clone.querySelector('#svg-viewport-group');
  if (mainG) {
    mainG.setAttribute('transform', 'translate(0, 0) scale(1)');
  }
  
  // Clean overlays / previews
  const previewC = clone.querySelector('#group-component-preview');
  if (previewC) previewC.innerHTML = '';
  
  const previewW = clone.querySelector('#group-wire-preview');
  if (previewW) previewW.innerHTML = '';
  
  const selectionG = clone.querySelector('#group-selection');
  if (selectionG) selectionG.innerHTML = '';

  const boardWidth = boardSize.cols * PAD_SPACING + PADDING * 2;
  const boardHeight = boardSize.rows * PAD_SPACING + PADDING * 2;
  
  clone.setAttribute('width', boardWidth);
  clone.setAttribute('height', boardHeight);
  clone.setAttribute('viewBox', `0 0 ${boardWidth} ${boardHeight}`);

  // Embed Stylesheet
  const style = document.createElementNS('http://www.w3.org/2000/svg', 'style');
  style.textContent = `
    svg { background-color: #0b0e14; }
    rect#pcb-background { fill: ${isSolderSide ? '#78350f' : '#14532d'}; stroke: #1e293b; stroke-width: 3.5px; }
    text { font-family: 'Inter', sans-serif; }
  `;
  clone.appendChild(style);

  return clone;
}

// Export Board PNG Image
function exportPNG() {
  const cleanSvg = generateCleanSVGElement();
  if (!cleanSvg) return;

  const serializer = new XMLSerializer();
  const svgStr = serializer.serializeToString(cleanSvg);
  const boardWidth = boardSize.cols * PAD_SPACING + PADDING * 2;
  const boardHeight = boardSize.rows * PAD_SPACING + PADDING * 2;

  const img = new Image();
  const svgBlob = new Blob([svgStr], { type: 'image/svg+xml;charset=utf-8' });
  const blobUrl = URL.createObjectURL(svgBlob);

  img.onload = () => {
    const canvas = document.createElement('canvas');
    canvas.width = boardWidth * 2; // 2x for high resolution DPI print
    canvas.height = boardHeight * 2;
    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.scale(2, 2);

    ctx.drawImage(img, 0, 0);

    const pngUrl = canvas.toDataURL('image/png');
    const link = document.createElement('a');
    link.href = pngUrl;
    link.download = `zeropcb_layout_${isSolderSide ? 'solder' : 'component'}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(blobUrl);
  };

  img.src = blobUrl;
}

// Update Status Bar helper hints
function updateStatusBarHelp() {
  if (activeTool === 'wire') {
    statusHelp.innerText = "Routing Wires: Left-click on any pad to place segment anchors. Press X to swap orthogonal corner angles. Double-click or click terminal node to complete. Esc to cancel.";
  } else if (activeTool === 'delete') {
    statusHelp.innerText = "Eraser Tool: Left-click on any component body or wire trace to delete it. Esc to return to Select.";
  } else if (activeTool === 'place' && placingComponent) {
    statusHelp.innerText = `Placing ${placingComponent.type.toUpperCase().replace('_', ' ')}: Move mouse to snap. Press R to rotate. Click to place. Esc to cancel.`;
  } else {
    statusHelp.innerText = "Select Tool: Click components or wire lines to select, edit values, or drag them. Press R to rotate selected component. Backspace/Delete to remove.";
  }
}

// Core Rendering Functions
function updateRender() {
  const boardWidth = boardSize.cols * PAD_SPACING + PADDING * 2;
  const boardHeight = boardSize.rows * PAD_SPACING + PADDING * 2;

  // Render Background rect dimensions
  bgRect.setAttribute('width', boardWidth - PADDING * 2 + 56);
  bgRect.setAttribute('height', boardHeight - PADDING * 2 + 56);
  bgRect.setAttribute('x', PADDING - 28);
  bgRect.setAttribute('y', PADDING - 28);
  
  bgRect.setAttribute('fill', isSolderSide ? '#78350f' : '#14532d'); // Brown backing vs green masking

  innerBorderRect.setAttribute('width', boardWidth - PADDING * 2 + 20);
  innerBorderRect.setAttribute('height', boardHeight - PADDING * 2 + 20);
  innerBorderRect.setAttribute('x', PADDING - 10);
  innerBorderRect.setAttribute('y', PADDING - 10);

  // Compute active net mapping
  const selectedNodeKey = hoveredPad ? `${hoveredPad.col}-${hoveredPad.row}` : null;
  const activeNet = getConnectedNet(hoveredPad ? hoveredPad.col : null, hoveredPad ? hoveredPad.row : null);

  renderBorderLabels();
  renderPads(activeNet);
  renderWires(activeNet);
  renderComponents(activeNet);
  
  renderSelectionOutlines();
}

function renderBorderLabels() {
  groupLabels.innerHTML = '';
  const boardWidth = boardSize.cols * PAD_SPACING + PADDING * 2;
  const boardHeight = boardSize.rows * PAD_SPACING + PADDING * 2;

  // Column headers (1 to cols)
  for (let c = 1; c <= boardSize.cols; c++) {
    const x = colToX(c, boardSize.cols, isSolderSide);
    
    // Top
    const lblTop = createSVG('text', {
      x, y: PADDING - 14,
      'font-size': '9.5', 'font-weight': '600', fill: 'var(--text-muted)',
      'text-anchor': 'middle', 'font-family': 'var(--font-mono)'
    });
    lblTop.textContent = c;
    groupLabels.appendChild(lblTop);

    // Bottom
    const lblBottom = createSVG('text', {
      x, y: boardHeight - PADDING + 22,
      'font-size': '9.5', 'font-weight': '600', fill: 'var(--text-muted)',
      'text-anchor': 'middle', 'font-family': 'var(--font-mono)'
    });
    lblBottom.textContent = c;
    groupLabels.appendChild(lblBottom);
  }

  // Row headers (A-Z, a-f)
  for (let r = 0; r < boardSize.rows; r++) {
    const y = rowToY(r);
    const label = getRowLabel(r);

    // Left
    const lblLeft = createSVG('text', {
      x: PADDING - 18, y: y + 3.5,
      'font-size': '10.5', 'font-weight': 'bold', fill: 'var(--text-muted)',
      'text-anchor': 'end', 'font-family': 'var(--font-mono)'
    });
    lblLeft.textContent = label;
    groupLabels.appendChild(lblLeft);

    // Right
    const lblRight = createSVG('text', {
      x: boardWidth - PADDING + 18, y: y + 3.5,
      'font-size': '10.5', 'font-weight': 'bold', fill: 'var(--text-muted)',
      'text-anchor': 'start', 'font-family': 'var(--font-mono)'
    });
    lblRight.textContent = label;
    groupLabels.appendChild(lblRight);
  }
}

function renderPads(activeNet) {
  groupPads.innerHTML = '';
  for (let r = 0; r < boardSize.rows; r++) {
    for (let c = 1; c <= boardSize.cols; c++) {
      const x = colToX(c, boardSize.cols, isSolderSide);
      const y = rowToY(r);
      const key = `${c}-${r}`;
      
      const isHovered = hoveredPad && hoveredPad.col === c && hoveredPad.row === r;
      const isNetConnected = activeNet.coords.has(key);
      
      let padColor = '#e2e8f0';
      let padStroke = '#94a3b8';
      let ringSize = 7.5;
      
      if (isNetConnected) {
        padColor = 'var(--accent-cyan)';
        padStroke = 'var(--accent-cyan)';
        ringSize = 8.5;
      } else if (isHovered) {
        padColor = 'var(--accent-pink)';
        padStroke = 'var(--accent-pink)';
        ringSize = 9.0;
      }

      const padGroup = createSVG('g', { style: 'pointer-events: none;' });
      
      // Copper annular ring
      const ring = createSVG('circle', {
        cx: x, cy: y, r: ringSize / 2,
        fill: isSolderSide ? '#d97706' : 'rgba(74, 85, 104, 0.4)',
        stroke: padStroke, 'stroke-width': '1.2',
        opacity: isSolderSide ? 0.9 : 0.5
      });
      padGroup.appendChild(ring);

      // Silver solder core
      const solder = createSVG('circle', {
        cx: x, cy: y, r: '2.2',
        fill: padColor, opacity: '0.9'
      });
      padGroup.appendChild(solder);

      // Drill hole
      const hole = createSVG('circle', {
        cx: x, cy: y, r: '0.85', fill: '#0b0e14'
      });
      padGroup.appendChild(hole);

      groupPads.appendChild(padGroup);
    }
  }
}

// Render Wires & Routing Preview
function renderWires(activeNet) {
  groupWires.innerHTML = '';
  groupWirePreview.innerHTML = '';

  const drawWirePath = (wire, isPreview = false) => {
    if (wire.points.length < 2) return;
    
    const pathData = wire.points.map((p, idx) => {
      const px = colToX(p.col, boardSize.cols, isSolderSide);
      const py = rowToY(p.row);
      return `${idx === 0 ? 'M' : 'L'} ${px} ${py}`;
    }).join(' ');

    const isSelected = selectedElements.some(el => el.id === wire.id);
    const isHovered = hoveredElement && hoveredElement.type === 'wire' && hoveredElement.id === wire.id;
    const isNetConnected = activeNet.wireIds.has(wire.id);

    let strokeWidth = isSolderSide ? 4.5 : 3.5;
    let filterEffect = 'none';

    if (isNetConnected) {
      filterEffect = 'url(#glow)';
      strokeWidth += 1.5;
    }

    const g = createSVG('g');

    // Render selection highlight border
    if (isSelected || isHovered) {
      const hColor = isSelected ? 'var(--accent-cyan)' : 'var(--accent-pink)';
      const selectBorder = createSVG('path', {
        d: pathData, fill: 'none', stroke: hColor,
        'stroke-width': strokeWidth + 4,
        'stroke-linecap': 'round', 'stroke-linejoin': 'round',
        'stroke-opacity': '0.4', style: 'pointer-events: none;'
      });
      g.appendChild(selectBorder);
    }

    // Invisible thick path for mouse click / hover accessibility
    if (!isPreview) {
      const hitPath = createSVG('path', {
        d: pathData, fill: 'none', stroke: 'transparent', 'stroke-width': '14',
        'stroke-linecap': 'round', 'stroke-linejoin': 'round',
        style: 'cursor: pointer;'
      });
      
      hitPath.addEventListener('mouseenter', () => hoveredElement = { type: 'wire', id: wire.id });
      hitPath.addEventListener('mouseleave', () => hoveredElement = null);
      hitPath.addEventListener('click', (e) => {
        e.stopPropagation();
        if (activeTool === 'delete') {
          deleteElement(wire.id);
        } else if (activeTool === 'select') {
          const isMulti = e.shiftKey || e.metaKey || e.ctrlKey;
          const isSel = selectedElements.some(el => el.id === wire.id);
          if (isMulti) {
            if (isSel) {
              setSelectedElements(selectedElements.filter(el => el.id !== wire.id));
            } else {
              setSelectedElements([...selectedElements, wire]);
            }
          } else {
            setSelectedElements([wire]);
          }
          updateRender();
        }
      });
      g.appendChild(hitPath);
    }

    // Visible Wire Path
    const visiblePath = createSVG('path', {
      d: pathData, fill: 'none', stroke: wire.color,
      'stroke-width': strokeWidth,
      'stroke-linecap': 'round', 'stroke-linejoin': 'round',
      opacity: isPreview ? 0.5 : isSolderSide ? 0.95 : 0.75,
      filter: filterEffect,
      style: 'pointer-events: none;'
    });
    g.appendChild(visiblePath);

    return g;
  };

  // Render all placed wires
  wires.forEach(wire => {
    const wireG = drawWirePath(wire);
    if (wireG) groupWires.appendChild(wireG);
  });

  // Render Wire drawing preview
  if (activeTool === 'wire' && tempWire && tempWire.points.length > 0 && hoveredPad) {
    const lastPt = tempWire.points[tempWire.points.length - 1];
    const path = getOrthogonalPath(lastPt, hoveredPad, routingMode);
    
    const previewWire = {
      id: 'wire_preview',
      color: tempWire.color,
      points: path
    };
    
    const previewG = drawWirePath(previewWire, true);
    if (previewG) groupWirePreview.appendChild(previewG);
  }
}

// Render Placed Components & Placing Preview
function renderComponents(activeNet) {
  groupComponents.innerHTML = '';
  groupComponentPreview.innerHTML = '';

  const drawComponent = (comp, isPreview = false) => {
    const { type, col, row, rotation, props, label, value } = comp;
    const pins = getComponentPins(type, col, row, rotation, props);
    if (pins.length === 0) return null;

    const ax = colToX(col, boardSize.cols, isSolderSide);
    const ay = rowToY(row);
    const angle = isSolderSide ? -rotation : rotation;
    const opacity = isPreview ? 0.45 : 1;

    const g = createSVG('g', {
      style: `opacity: ${opacity}; pointer-events: all;`
    });

    if (!isPreview) {
      g.addEventListener('mouseenter', () => hoveredElement = { type: 'comp', id: comp.id });
      g.addEventListener('mouseleave', () => hoveredElement = null);
      g.addEventListener('click', (e) => {
        e.stopPropagation();
        if (activeTool === 'delete') {
          deleteElement(comp.id);
        } else if (activeTool === 'select') {
          const isMulti = e.shiftKey || e.metaKey || e.ctrlKey;
          const isSel = selectedElements.some(el => el.id === comp.id);
          if (isMulti) {
            if (isSel) {
              setSelectedElements(selectedElements.filter(el => el.id !== comp.id));
            } else {
              setSelectedElements([...selectedElements, comp]);
            }
          } else {
            setSelectedElements([comp]);
          }
          updateRender();
        }
      });
    }

    // 2-Pin helper geometries
    const p1 = pins[0];
    const p2 = pins[pins.length - 1];
    const px1 = colToX(p1.col, boardSize.cols, isSolderSide);
    const py1 = rowToY(p1.row);
    const px2 = colToX(p2.col, boardSize.cols, isSolderSide);
    const py2 = rowToY(p2.row);

    const dx = px2 - px1;
    const dy = py2 - py1;
    const len = Math.sqrt(dx * dx + dy * dy);
    const componentAngle = Math.atan2(dy, dx) * 180 / Math.PI;

    // Render by type
    if (type === 'resistor') {
      const compGroup = createSVG('g', { transform: `translate(${px1}, ${py1}) rotate(${componentAngle})` });
      
      // Wire leads
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: 12, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2.5' }));
      compGroup.appendChild(createSVG('line', { x1: len - 12, y1: 0, x2: len, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2.5' }));
      
      // Body
      compGroup.appendChild(createSVG('rect', { x: 12, y: -6, width: len - 24, height: 12, rx: 3, fill: '#e2e8f0', stroke: '#475569', 'stroke-width': '2' }));
      // Color stripes
      compGroup.appendChild(createSVG('rect', { x: 18, y: -6, width: 3, height: 12, fill: '#8b5cf6' })); // violet
      compGroup.appendChild(createSVG('rect', { x: 25, y: -6, width: 3, height: 12, fill: '#f59e0b' })); // orange
      compGroup.appendChild(createSVG('rect', { x: 32, y: -6, width: 3, height: 12, fill: '#ef4444' })); // red
      
      // Value text
      const valText = createSVG('text', {
        x: len / 2, y: 3, 'font-size': '8', 'font-weight': 'bold', fill: '#0f172a',
        'text-anchor': 'middle', transform: (componentAngle > 90 || componentAngle < -90) ? `rotate(180, ${len/2}, 0)` : ''
      });
      valText.textContent = value || '10k';
      compGroup.appendChild(valText);
      
      g.appendChild(compGroup);

      // Label designator
      const labelText = createSVG('text', {
        x: (px1 + px2) / 2, y: ((py1 + py2) / 2) - 12, 'font-size': '10', 'font-weight': 'bold',
        fill: 'var(--text-secondary)', 'text-anchor': 'middle'
      });
      labelText.textContent = label;
      g.appendChild(labelText);

    } else if (type === 'capacitor_ceramic') {
      const compGroup = createSVG('g', { transform: `translate(${px1}, ${py1}) rotate(${componentAngle})` });
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: len/2 - 4, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      compGroup.appendChild(createSVG('line', { x1: len/2 + 4, y1: 0, x2: len, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      
      // Disc circle
      compGroup.appendChild(createSVG('circle', { cx: len / 2, cy: 0, r: 7, fill: '#fb923c', stroke: '#c2410c', 'stroke-width': '2' }));
      const valText = createSVG('text', { x: len / 2, y: 2.5, 'font-size': '7.5', 'font-weight': 'bold', fill: '#ffffff', 'text-anchor': 'middle' });
      valText.textContent = 'C';
      compGroup.appendChild(valText);
      g.appendChild(compGroup);

      const labelText = createSVG('text', {
        x: (px1 + px2) / 2, y: ((py1 + py2) / 2) - 12, 'font-size': '10', 'font-weight': 'bold',
        fill: 'var(--text-secondary)', 'text-anchor': 'middle'
      });
      labelText.textContent = label;
      g.appendChild(labelText);

    } else if (type === 'capacitor_electrolytic') {
      const compGroup = createSVG('g', { transform: `translate(${px1}, ${py1}) rotate(${componentAngle})` });
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: len/2 - 5, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      compGroup.appendChild(createSVG('line', { x1: len/2 + 5, y1: 0, x2: len, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      
      // Cylinder circle
      compGroup.appendChild(createSVG('circle', { cx: len / 2, cy: 0, r: 8, fill: '#1e293b', stroke: '#64748b', 'stroke-width': '2' }));
      
      // Minus strip arc
      const minusArc = createSVG('path', {
        d: `M 6,-8 A 8,8 0 0,1 6,8`, transform: `translate(${len/2 - 6}, 0)`,
        fill: 'none', stroke: '#e2e8f0', 'stroke-width': '3'
      });
      compGroup.appendChild(minusArc);
      
      // Plus symbol
      const plus = createSVG('text', { x: len/2 - 5, y: 3, 'font-size': '8', 'font-weight': 'bold', fill: '#22c55e', 'text-anchor': 'middle' });
      plus.textContent = '+';
      compGroup.appendChild(plus);
      g.appendChild(compGroup);

      const labelText = createSVG('text', {
        x: (px1 + px2) / 2, y: ((py1 + py2) / 2) - 12, 'font-size': '10', 'font-weight': 'bold',
        fill: 'var(--text-secondary)', 'text-anchor': 'middle'
      });
      labelText.textContent = label;
      g.appendChild(labelText);

    } else if (type === 'led') {
      const compGroup = createSVG('g', { transform: `translate(${px1}, ${py1}) rotate(${componentAngle})` });
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: len, y2: 0, stroke: '#cbd5e1', 'stroke-width': '1.5' }));
      
      // LED Bulb
      const ledColor = props.color || '#ff0055';
      compGroup.appendChild(createSVG('circle', { cx: len / 2, cy: 0, r: 9, fill: ledColor, 'fill-opacity': '0.4', stroke: ledColor, 'stroke-width': '2' }));
      // Flat side cathode (pin 2 side)
      compGroup.appendChild(createSVG('line', { x1: len/2 + 6, y1: -6, x2: len/2 + 6, y2: 6, stroke: ledColor, 'stroke-width': '2' }));
      // Internal schematic triangle
      compGroup.appendChild(createSVG('polygon', { points: `${len/2 - 4},-3 ${len/2 - 4},3 ${len/2 + 2},0`, fill: 'none', stroke: ledColor, 'stroke-width': '1.5' }));
      
      g.appendChild(compGroup);

      const labelText = createSVG('text', {
        x: (px1 + px2) / 2, y: ((py1 + py2) / 2) - 13, 'font-size': '10', 'font-weight': 'bold',
        fill: 'var(--text-secondary)', 'text-anchor': 'middle'
      });
      labelText.textContent = label;
      g.appendChild(labelText);

    } else if (type === 'diode') {
      const compGroup = createSVG('g', { transform: `translate(${px1}, ${py1}) rotate(${componentAngle})` });
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: 10, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      compGroup.appendChild(createSVG('line', { x1: len - 10, y1: 0, x2: len, y2: 0, stroke: '#cbd5e1', 'stroke-width': '2' }));
      
      // Diode body
      compGroup.appendChild(createSVG('rect', { x: 10, y: -5, width: len - 20, height: 10, fill: '#1e293b', stroke: '#475569', 'stroke-width': '1.5' }));
      // Cathode band (near pin 2)
      compGroup.appendChild(createSVG('rect', { x: len - 16, y: -5, width: 4, height: 10, fill: '#e2e8f0' }));
      
      g.appendChild(compGroup);

      const labelText = createSVG('text', {
        x: (px1 + px2) / 2, y: ((py1 + py2) / 2) - 12, 'font-size': '10', 'font-weight': 'bold',
        fill: 'var(--text-secondary)', 'text-anchor': 'middle'
      });
      labelText.textContent = label;
      g.appendChild(labelText);

    } else if (type === 'ic') {
      const compGroup = createSVG('g', { transform: `translate(${ax}, ${ay}) rotate(${angle})` });
      const pinCount = parseInt(props.pins) || 8;
      const width = 3 * PAD_SPACING;
      const height = (pinCount / 2) * PAD_SPACING;

      // IC metal pins
      pins.forEach((pin, i) => {
        const isLeftSide = i < pinCount / 2;
        const px = isLeftSide ? 0 : width;
        const py = (isLeftSide ? i : (pinCount - 1 - i)) * PAD_SPACING;
        compGroup.appendChild(createSVG('line', { x1: px, y1: py, x2: isLeftSide ? -6 : width + 6, y2: py, stroke: '#94a3b8', 'stroke-width': '3.5', 'stroke-linecap': 'round' }));
      });

      // Plastic body package
      compGroup.appendChild(createSVG('rect', { x: -6, y: -6, width: width + 12, height: height + 12, rx: 4, fill: '#181c26', stroke: '#475569', 'stroke-width': '2.5' }));
      // Notch on top
      compGroup.appendChild(createSVG('path', { d: `M ${width/2 - 8},-6 A 8,8 0 0,0 ${width/2 + 8},-6`, fill: '#0b0e14', stroke: '#475569', 'stroke-width': '2' }));
      // Pin 1 red dot
      compGroup.appendChild(createSVG('circle', { cx: 2, cy: 0, r: 2.5, fill: '#ef4444' }));

      // Value & Labels
      const valT = createSVG('text', { x: width/2, y: height/2, 'font-size': '11', 'font-weight': 'bold', fill: '#ffffff', 'text-anchor': 'middle', 'alignment-baseline': 'middle' });
      valT.textContent = value || 'IC';
      compGroup.appendChild(valT);

      const labelT = createSVG('text', { x: width/2, y: height + 22, 'font-size': '10', 'font-weight': 'bold', fill: 'var(--text-secondary)', 'text-anchor': 'middle' });
      labelT.textContent = label;
      compGroup.appendChild(labelT);

      g.appendChild(compGroup);

    } else if (type === 'transistor') {
      const compGroup = createSVG('g', { transform: `translate(${ax}, ${ay}) rotate(${angle})` });
      
      // Lead lines
      compGroup.appendChild(createSVG('line', { x1: 0, y1: 0, x2: 0, y2: -6, stroke: '#cbd5e1', 'stroke-width': '1.5' }));
      compGroup.appendChild(createSVG('line', { x1: PAD_SPACING, y1: 0, x2: PAD_SPACING, y2: -12, stroke: '#cbd5e1', 'stroke-width': '1.5' }));
      compGroup.appendChild(createSVG('line', { x1: PAD_SPACING * 2, y1: 0, x2: PAD_SPACING * 2, y2: -6, stroke: '#cbd5e1', 'stroke-width': '1.5' }));
      
      // TO-92 body
      const bodyG = createSVG('g', { transform: `translate(${PAD_SPACING}, -12)` });
      bodyG.appendChild(createSVG('path', { d: 'M -9,-6 L 9,-6 A 9,9 0 0,1 -9,-6 Z', fill: '#1e293b', stroke: '#475569', 'stroke-width': '1.5' }));
      const valT = createSVG('text', { x: 0, y: -0.5, 'font-size': '7', 'font-weight': 'bold', fill: '#ffffff', 'text-anchor': 'middle' });
      valT.textContent = 'Q';
      bodyG.appendChild(valT);
      
      compGroup.appendChild(bodyG);

      const labelT = createSVG('text', { x: PAD_SPACING, y: 22, 'font-size': '9', 'font-weight': 'bold', fill: 'var(--text-secondary)', 'text-anchor': 'middle' });
      labelT.textContent = label;
      compGroup.appendChild(labelT);

      g.appendChild(compGroup);

    } else if (type === 'header') {
      const compGroup = createSVG('g', { transform: `translate(${ax}, ${ay}) rotate(${angle})` });
      const headerPins = parseInt(props.pins) || 4;
      const headerRows = parseInt(props.rows) || 1;

      for (let rIdx = 0; rIdx < headerRows; rIdx++) {
        const rowG = createSVG('g', { transform: `translate(0, ${rIdx * PAD_SPACING})` });
        for (let pIdx = 0; pIdx < headerPins; pIdx++) {
          const pinG = createSVG('g', { transform: `translate(${pIdx * PAD_SPACING}, 0)` });
          
          // Casing backing
          pinG.appendChild(createSVG('rect', { x: -8, y: -8, width: 16, height: 16, fill: '#111827', stroke: '#374151', 'stroke-width': '1', rx: 2 }));
          // Gold Pin
          pinG.appendChild(createSVG('rect', { x: -2.5, y: -2.5, width: 5, height: 5, fill: '#fbbf24', rx: 0.5 }));
          rowG.appendChild(pinG);
        }
        compGroup.appendChild(rowG);
      }

      const labelT = createSVG('text', { x: (headerPins - 1) * PAD_SPACING / 2, y: headerRows * PAD_SPACING + 10, 'font-size': '9', 'font-weight': 'bold', fill: 'var(--text-secondary)', 'text-anchor': 'middle' });
      labelT.textContent = label;
      compGroup.appendChild(labelT);

      g.appendChild(compGroup);

    } else if (type === 'custom') {
      const compGroup = createSVG('g', { transform: `translate(${ax}, ${ay}) rotate(${angle})` });
      const pinsX = parseInt(props.pinsX) || 3;
      const pinsY = parseInt(props.pinsY) || 3;

      compGroup.appendChild(createSVG('rect', {
        x: -12, y: -12,
        width: (pinsX - 1) * PAD_SPACING + 24,
        height: (pinsY - 1) * PAD_SPACING + 24,
        fill: 'rgba(56, 189, 248, 0.05)', stroke: 'var(--accent-blue)', 'stroke-width': '2', 'stroke-dasharray': '4 2', rx: 4
      }));

      const valT = createSVG('text', { x: (pinsX - 1) * PAD_SPACING / 2, y: (pinsY - 1) * PAD_SPACING / 2, 'font-size': '9', 'font-weight': 'bold', fill: 'var(--accent-blue)', 'text-anchor': 'middle', 'alignment-baseline': 'middle' });
      valT.textContent = value || 'Module';
      compGroup.appendChild(valT);

      const labelT = createSVG('text', { x: (pinsX - 1) * PAD_SPACING / 2, y: pinsY * PAD_SPACING + 10, 'font-size': '9', 'font-weight': 'bold', fill: 'var(--text-secondary)', 'text-anchor': 'middle' });
      labelT.textContent = label;
      compGroup.appendChild(labelT);

      g.appendChild(compGroup);
    }

    return g;
  };

  // Render placed components
  components.forEach(comp => {
    const compG = drawComponent(comp);
    if (compG) groupComponents.appendChild(compG);
  });

  // Render placing preview
  if (activeTool === 'place' && placingComponent && hoveredPad) {
    const tempComp = {
      id: 'comp_preview',
      type: placingComponent.type,
      col: hoveredPad.col,
      row: hoveredPad.row,
      rotation: placingComponent.rotation,
      props: placingComponent.props,
      label: placingComponent.props.label || 'U?',
      value: placingComponent.props.value || ''
    };
    const previewG = drawComponent(tempComp, true);
    if (previewG) groupComponentPreview.appendChild(previewG);
  }
}

// Draw Selection overlays
function renderSelectionOutlines() {
  groupSelection.innerHTML = '';
  if (selectedElements.length === 0) return;

  selectedElements.forEach(selectedElement => {
    if (selectedElement.type === 'wire') return;

    const comp = components.find(c => c.id === selectedElement.id);
    if (!comp) return;

    const pins = getComponentPins(comp.type, comp.col, comp.row, comp.rotation, comp.props);
    if (pins.length === 0) return;

    const p1 = pins[0];
    const p2 = pins[pins.length - 1];
    const px1 = colToX(p1.col, boardSize.cols, isSolderSide);
    const py1 = rowToY(p1.row);
    const px2 = colToX(p2.col, boardSize.cols, isSolderSide);
    const py2 = rowToY(p2.row);

    const dx = px2 - px1;
    const dy = py2 - py1;
    const len = Math.sqrt(dx * dx + dy * dy);
    const componentAngle = Math.atan2(dy, dx) * 180 / Math.PI;

    const ax = colToX(comp.col, boardSize.cols, isSolderSide);
    const ay = rowToY(comp.row);
    const angle = isSolderSide ? -comp.rotation : comp.rotation;

    // Draw border outline rings
    if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode', 'led'].includes(comp.type)) {
      const outline = createSVG('rect', {
        x: -8, y: -8, width: len + 16, height: 16, fill: 'none',
        stroke: 'var(--accent-cyan)', 'stroke-width': '1.5', 'stroke-dasharray': '3 3',
        transform: `translate(${px1}, ${py1}) rotate(${componentAngle})`
      });
      groupSelection.appendChild(outline);
    } else if (comp.type === 'ic') {
      const pinCount = comp.props.pins || 8;
      const width = 3 * PAD_SPACING;
      const height = (pinCount / 2) * PAD_SPACING;
      
      const outline = createSVG('rect', {
        x: -10, y: -8, width: width + 20, height: height + 16, fill: 'none',
        stroke: 'var(--accent-cyan)', 'stroke-width': '1.5', 'stroke-dasharray': '3 3', rx: 4,
        transform: `translate(${ax}, ${ay}) rotate(${angle})`
      });
      groupSelection.appendChild(outline);
    } else if (comp.type === 'transistor') {
      const outline = createSVG('circle', {
        cx: ax + PAD_SPACING, cy: ay, r: 18, fill: 'none',
        stroke: 'var(--accent-cyan)', 'stroke-width': '1.5', 'stroke-dasharray': '3 3',
        transform: `rotate(${angle}, ${ax + PAD_SPACING}, ${ay})`
      });
      groupSelection.appendChild(outline);
    } else if (comp.type === 'header') {
      const headerPins = comp.props.pins || 4;
      const headerRows = comp.props.rows || 1;
      const outline = createSVG('rect', {
        x: -8, y: -8, width: headerPins * PAD_SPACING + 16 - (PAD_SPACING - 8), height: headerRows * PAD_SPACING + 16 - (PAD_SPACING - 8), fill: 'none',
        stroke: 'var(--accent-cyan)', 'stroke-width': '1.5', 'stroke-dasharray': '3 3', rx: 4,
        transform: `translate(${ax}, ${ay}) rotate(${angle})`
      });
      groupSelection.appendChild(outline);
    } else if (comp.type === 'custom') {
      const pinsX = comp.props.pinsX || 3;
      const pinsY = comp.props.pinsY || 3;
      const outline = createSVG('rect', {
        x: -16, y: -16,
        width: (pinsX - 1) * PAD_SPACING + 32,
        height: (pinsY - 1) * PAD_SPACING + 32,
        fill: 'none',
        stroke: 'var(--accent-cyan)', 'stroke-width': '1.5', 'stroke-dasharray': '3 3', rx: 4,
        transform: `translate(${ax}, ${ay}) rotate(${angle})`
      });
      groupSelection.appendChild(outline);
    }

    // Draw pin name labels as nice pills above the pads!
    pins.forEach(pin => {
      const px = colToX(pin.col, boardSize.cols, isSolderSide);
      const py = rowToY(pin.row);

      const pinLabelGroup = createSVG('g', { style: 'pointer-events: none;' });

      // Black background pill for legibility
      const textWidth = Math.max(16, pin.name.length * 5 + 4);
      pinLabelGroup.appendChild(createSVG('rect', {
        x: px - textWidth / 2, y: py - 16,
        width: textWidth, height: 10, rx: 2,
        fill: '#0f172a', stroke: 'var(--accent-cyan)', 'stroke-width': '0.5',
        opacity: '0.85'
      }));

      const text = createSVG('text', {
        x: px, y: py - 8.5,
        'font-size': '6.5px', 'font-weight': 'bold',
        fill: 'var(--accent-cyan)', 'text-anchor': 'middle'
      });
      text.textContent = pin.name;
      pinLabelGroup.appendChild(text);

      groupSelection.appendChild(pinLabelGroup);
    });
  });
}

// Update Bill of Materials (BOM) Table
function updateBOM() {
  const container = document.getElementById('bom-table-container');
  const countBadge = document.getElementById('bom-count-badge');
  
  if (components.length === 0) {
    countBadge.innerText = '(0 components)';
    container.innerHTML = `
      <p style="font-size: 12px; color: var(--text-muted); text-align: center; padding: 16px;">
        No components placed yet. Add components from the library to build your BOM.
      </p>
    `;
    return;
  }

  countBadge.innerText = `(${components.length} components)`;
  
  const aggregated = {};
  components.forEach(comp => {
    let typeName = comp.type.toUpperCase().replace('_', ' ');
    if (comp.type === 'ic') typeName = 'IC (DIP)';
    else if (comp.type === 'led') typeName = 'LED';
    else if (comp.type === 'capacitor_electrolytic') typeName = 'Electrolytic Cap';
    else if (comp.type === 'capacitor_ceramic') typeName = 'Ceramic Cap';
    
    let valueDetail = comp.value || '';
    if (comp.type === 'led') {
      const hexToColor = {
        '#ff0055': 'Red',
        '#39ff14': 'Green',
        '#38bdf8': 'Blue',
        '#facc15': 'Yellow',
        '#ffffff': 'White'
      };
      valueDetail = hexToColor[comp.props?.color] || comp.props?.color || 'Red';
    } else if (comp.type === 'ic') {
      valueDetail = `${comp.value || 'Generic'} (DIP-${comp.props?.pins || 8})`;
    } else if (comp.type === 'header') {
      valueDetail = `${comp.props?.rows || 1}x${comp.props?.pins || 4} Header`;
    } else if (comp.type === 'custom') {
      valueDetail = `${comp.value || 'Module'} (${comp.props?.pinsX || 3}x${comp.props?.pinsY || 3})`;
    } else if (['resistor', 'capacitor_electrolytic', 'capacitor_ceramic', 'diode'].includes(comp.type)) {
      valueDetail = `${comp.value || ''} [${comp.props?.spacing || 2} holes]`;
    }

    const key = `${comp.type}_${valueDetail}`;
    
    if (!aggregated[key]) {
      aggregated[key] = {
        type: typeName,
        value: valueDetail,
        count: 0,
        refs: []
      };
    }
    
    aggregated[key].count += 1;
    if (comp.label) {
      aggregated[key].refs.push(comp.label);
    }
  });

  // Render Table HTML
  let tableHTML = `
    <table class="bom-table">
      <thead>
        <tr>
          <th>Component Type</th>
          <th>Value / Details</th>
          <th>Qty</th>
          <th>Designators (References)</th>
        </tr>
      </thead>
      <tbody>
  `;

  Object.values(aggregated).forEach(item => {
    // Sort refs naturally
    const sortedRefs = item.refs.sort((a, b) => {
      const aNum = parseInt(a.replace(/\D/g, '')) || 0;
      const bNum = parseInt(b.replace(/\D/g, '')) || 0;
      const aAlpha = a.replace(/\d/g, '');
      const bAlpha = b.replace(/\d/g, '');
      if (aAlpha !== bAlpha) return aAlpha.localeCompare(bAlpha);
      return aNum - bNum;
    }).join(', ');

    tableHTML += `
      <tr>
        <td style="font-weight: 600; color: var(--text-primary);">${item.type}</td>
        <td style="font-family: var(--font-mono); font-size: 11px;">${item.value}</td>
        <td style="font-weight: bold; color: var(--accent-cyan);">${item.count}</td>
        <td style="letter-spacing: 0.3px;">${sortedRefs}</td>
      </tr>
    `;
  });

  tableHTML += `
      </tbody>
    </table>
  `;

  container.innerHTML = tableHTML;
}
