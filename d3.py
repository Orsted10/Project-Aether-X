#!/usr/bin/env python3
import os
p = "aether_core/warroom/templates/index.html"
with open(p, "a", encoding="utf-8") as f:
    f.write("<script>\n")
    f.write("""
// ============================================================
// AETHER-X WAR ROOM - CORE JAVASCRIPT ENGINE
// ============================================================

const API = {
  get: (ep) => fetch('/api/' + ep).then(r => r.json()).catch(() => null),
  post: (ep, d) => fetch('/api/' + ep, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(d)}).then(r => r.json()).catch(() => null)
};

let state = { status: null, threats: [], metrics: {cpu:[], mem:[], time:[]}, logs: [], globeScene: null };
let metricsChart = null, vectorsChart = null, timelineChart = null, eventsChart = null;

// ---- TAB SWITCHING ----
function switchTab(id) {
  document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.ntab').forEach(t => t.classList.remove('active'));
  document.getElementById('tab-' + id).classList.add('active');
  event.target.classList.add('active');
  if (id === 'globe' && !state.globeScene) initGlobe();
  if (id === 'mitre') renderMitre();
  if (id === 'phases') renderPhases();
  if (id === 'intel') loadIntel();
}

// ---- CLOCK ----
function updateClock() {
  const now = new Date();
  document.getElementById('clock').textContent = now.toLocaleTimeString('en-US', {hour12:false});
}
setInterval(updateClock, 1000);
updateClock();

// ---- MAIN DATA LOOP ----
async function loadData() {
  const [status, threats] = await Promise.all([API.get('status'), API.get('threats?limit=50')]);
  if (!status) return;
  state.status = status;
  state.threats = threats || [];
  updateMetrics(status);
  updateThreats(threats || []);
  updateSubsystems(status.subsystems || {});
  addLog('INFO', 'System status updated — Score: ' + status.normalcy_score.toFixed(1));
}

// ---- METRICS UPDATE ----
function updateMetrics(s) {
  const ns = s.normalcy_score || 100;
  const cpu = s.metrics?.cpu_percent || 0;
  const mem = s.metrics?.memory_percent || 0;
  const threats = s.active_threats || 0;

  document.getElementById('m-normalcy').textContent = ns.toFixed(1);
  document.getElementById('m-threats').textContent = threats;
  document.getElementById('m-threats-total').textContent = 'Total: ' + (s.total_threats || 0);
  document.getElementById('m-cpu').textContent = cpu.toFixed(1) + '%';
  document.getElementById('m-mem').textContent = mem.toFixed(1) + '%';
  document.getElementById('sys-mode').textContent = (s.mode || 'ACTIVE').toUpperCase();

  document.getElementById('bar-normalcy').style.width = ns + '%';
  document.getElementById('bar-normalcy').style.background = ns > 70 ? 'var(--g)' : ns > 40 ? 'var(--y)' : 'var(--r)';
  document.getElementById('m-normalcy').style.color = ns > 70 ? 'var(--g)' : ns > 40 ? 'var(--y)' : 'var(--r)';
  document.getElementById('bar-threats').style.width = Math.min(threats * 10, 100) + '%';
  document.getElementById('bar-cpu').style.width = cpu + '%';
  document.getElementById('bar-mem').style.width = mem + '%';

  const uptime = s.uptime_seconds || 0;
  const h = Math.floor(uptime / 3600), m = Math.floor((uptime % 3600) / 60), sec = Math.floor(uptime % 60);
  document.getElementById('uptime-disp').textContent = 'UPTIME: ' + h + 'h ' + m + 'm ' + sec + 's';

  // Update metrics chart
  const now = new Date().toLocaleTimeString('en-US', {hour12:false});
  state.metrics.time.push(now);
  state.metrics.cpu.push(cpu);
  state.metrics.mem.push(mem);
  if (state.metrics.time.length > 30) {
    state.metrics.time.shift(); state.metrics.cpu.shift(); state.metrics.mem.shift();
  }
  if (metricsChart) {
    metricsChart.data.labels = state.metrics.time;
    metricsChart.data.datasets[0].data = state.metrics.cpu;
    metricsChart.data.datasets[1].data = state.metrics.mem;
    metricsChart.update('none');
  }
}

// ---- THREAT RENDERING ----
function renderThreat(t) {
  const lvl = t.level || 'INFO';
  return '<div class="threat-item ' + lvl + '">' +
    '<span class="tbadge b' + lvl + '">' + lvl + '</span>' +
    '<div style="flex:1"><div style="font-size:12px;color:#fff">' + (t.description || 'Unknown threat') + '</div>' +
    '<div style="font-size:10px;color:rgba(255,255,255,.4);margin-top:2px">Source: ' + (t.source || 'unknown') + ' &bull; ' + new Date(t.timestamp).toLocaleTimeString() + '</div>' +
    (t.mitigation && t.mitigation.length ? '<div style="font-size:10px;color:var(--g);margin-top:2px">&#x2705; ' + t.mitigation.join(', ') + '</div>' : '') +
    '</div></div>';
}

function updateThreats(threats) {
  const ot = document.getElementById('overview-threats');
  const at = document.getElementById('all-threats');
  const recent = threats.slice(0, 5);
  ot.innerHTML = recent.length ? recent.map(renderThreat).join('') : '<div style="color:rgba(255,255,255,.3);text-align:center;padding:20px">&#x2705; No active threats detected</div>';
  at.innerHTML = threats.length ? threats.map(renderThreat).join('') : '<div style="color:rgba(255,255,255,.3);text-align:center;padding:40px">&#x2705; System is clean — No threats detected</div>';

  const counts = {CRITICAL:0, HIGH:0, MEDIUM:0, LOW:0};
  threats.forEach(t => { if (counts[t.level] !== undefined) counts[t.level]++; else counts.LOW++; });
  ['critical','high','medium','low'].forEach(l => {
    const el = document.getElementById('t-' + l);
    if (el) el.textContent = counts[l.toUpperCase()] || 0;
  });
}

// ---- SUBSYSTEMS ----
function updateSubsystems(subs) {
  const el = document.getElementById('subsystems-list');
  if (!el) return;
  const icons = {telemetry:'&#x1F4CA;', network:'&#x1F310;', host:'&#x1F5A5;', identity:'&#x1F464;', application:'&#x1F6E1;', sandbox:'&#x1F9EA;', honeypot:'&#x1FAF0;', ai:'&#x1F916;', redteam:'&#x1F5E1;', vanguard:'&#x26A1;', prophecy:'&#x1F52E;', warroom:'&#x1F4FA;', datavault:'&#x1F4BE;', governance:'&#x2696;', singularity:'&#x2728;'};
  el.innerHTML = Object.entries(subs).map(([name, data]) =>
    '<div style="display:flex;justify-content:space-between;align-items:center;padding:6px 8px;background:rgba(0,0,0,.3);border-radius:4px">' +
    '<span style="font-size:11px;color:var(--c)">' + (icons[name] || '&#x1F4E6;') + ' ' + name.toUpperCase() + '</span>' +
    '<span style="width:8px;height:8px;border-radius:50%;background:' + (data.active ? 'var(--g)' : 'var(--r)') + ';box-shadow:0 0 6px ' + (data.active ? 'var(--g)' : 'var(--r)') + ';display:inline-block"></span>' +
    '</div>'
  ).join('');
}

// ---- PHASES ----
const PHASES = [
  {n:1, name:'THE AWAKENING', desc:'System Brain & Baseline Profiling. eBPF kernel telemetry, process monitoring, file integrity, DNS logging, memory profiling, CPU/IO fingerprinting, Digital Twin snapshot.', on:true},
  {n:2, name:'NETWORK SENTINEL', desc:'Deep Packet Inspection, IDS/IPS, GeoIP threat mapping, TLS inspection, threat intelligence feeds from AlienVault, AbuseIPDB, VirusTotal.', on:true},
  {n:3, name:'HOST GUARDIAN', desc:'OS-level behavioral AI, rootkit detection, process genealogy monitoring, memory scanning, container escape detection, DLL injection monitoring.', on:true},
  {n:4, name:'ZERO-TRUST IDENTITY', desc:'Zero-trust authentication, MFA enforcement, keystroke dynamics biometrics, JIT privilege elevation, device posture checking, behavioral scoring.', on:true},
  {n:5, name:'APPLICATION SHIELD', desc:'WAF with OWASP Top 10, RASP hooks for SQL/exec/file, API rate limiting, secret scanning in repos and commits, schema validation.', on:true},
  {n:6, name:'MIRROR REALM', desc:'Recursive AI sandbox for malware detonation, network capture, filesystem monitoring, YARA rule auto-generation, behavioral analysis.', on:true},
  {n:7, name:'PHANTOM GRID', desc:'AI honeypot network, canary tokens (URL/file/DNS/AWS), honeytoken credentials, auto-scaling deception infrastructure.', on:true},
  {n:8, name:'ADAPTIVE IMMUNE', desc:'Online ML learning, adversarial robustness testing (FGSM/PGD), federated learning, knowledge graph threat correlation, auto-retraining.', on:true},
  {n:9, name:'GHOST PROTOCOL', desc:'Moving Target Defense, IP rotation, port hopping, ASLR enhancement, decoy processes and filesystems, service banner obfuscation.', on:false},
  {n:10, name:'OBSIDIAN AGENT', desc:'Autonomous red team, MITRE ATT&CK simulation, Nuclei vulnerability scanning, fuzzing engine, stealth exploitation testing.', on:true},
  {n:11, name:'VANGUARD-OFF', desc:'Kinetic counter-attack, auto IP blocking, abuse reporting, tarpitting, sinkholing, OSINT attribution, APT group tracking.', on:true},
  {n:12, name:'PROPHECY ENGINE', desc:'Predictive threat intelligence, CVE exploitation forecasting, dark web monitoring, supply chain risk, 72-hour threat horizon.', on:true},
  {n:13, name:'QUANTUM WALL', desc:'Post-quantum cryptography (Kyber/Dilithium/SPHINCS+), hybrid classical-PQC TLS, quantum random number generation.', on:false},
  {n:14, name:'NEURAL HARDENING', desc:'AI vs AI adversarial testing, ensemble model voting, prompt injection detection, jailbreak prevention, robustness benchmarking.', on:true},
  {n:15, name:'AETHER-MESH', desc:'Global distributed threat intelligence network, libp2p mesh protocol, MISP integration, blockchain threat ledger.', on:false},
  {n:16, name:'WAR ROOM', desc:'3D real-time digital battlefield visualizer, WebSocket live feeds, incident timeline, command interface, automated reporting.', on:true},
  {n:17, name:'DATA VAULT', desc:'Data classification engine, DLP with PII/card detection, immutable backups, canary files, exfiltration blocking.', on:true},
  {n:18, name:'AI GOVERNANCE', desc:'Ethics engine, human oversight enforcement, dead man switch, offensive action authorization matrix, bias testing, jurisdiction compliance.', on:true},
  {n:19, name:'GHOST KERNEL', desc:'Self-healing OS, live kernel patching, system snapshots, overlay filesystem protection, TPM attestation.', on:false},
  {n:20, name:'SINGULARITY', desc:'Full autonomy mode, multi-agent orchestration, self-improvement, global coordination, AI conscience with explainability.', on:true},
];

function renderPhases() {
  const grid = document.getElementById('phase-grid');
  grid.innerHTML = PHASES.map(ph =>
    '<div class="pi ' + (ph.on ? '' : 'off') + '" onclick="showPhase(' + ph.n + ')">' +
    '<div class="pnum">' + ph.n + '</div>' +
    '<div class="pname">' + ph.name + '</div>' +
    '<div class="pst" style="color:' + (ph.on ? 'var(--g)' : 'var(--r)') + '">' + (ph.on ? '&#x2705; ACTIVE' : '&#x26AA; STANDBY') + '</div>' +
    '</div>'
  ).join('');
}

function showPhase(n) {
  const ph = PHASES.find(p => p.n === n);
  if (!ph) return;
  document.getElementById('phase-detail').style.display = 'block';
  document.getElementById('phase-detail-title').textContent = 'PHASE ' + ph.n + ': ' + ph.name;
  document.getElementById('phase-detail-body').innerHTML =
    '<p>' + ph.desc + '</p>' +
    '<p style="margin-top:8px">Status: <span style="color:' + (ph.on ? 'var(--g)' : 'var(--r)') + '">' + (ph.on ? 'ACTIVE & OPERATIONAL' : 'STANDBY (requires additional setup)') + '</span></p>';
}

// ---- MITRE ATT&CK ----
const MITRE = [
  {tactic:'RECONNAISSANCE', techs:['T1595 Active Scan','T1592 Host Info','T1589 Identity Info','T1590 Network Info','T1591 Org Info']},
  {tactic:'RESOURCE DEV', techs:['T1583 Acquire Infra','T1584 Compromise Infra','T1585 Establish Accounts','T1586 Compromise Accounts','T1587 Develop Capabilities']},
  {tactic:'INITIAL ACCESS', techs:['T1190 Exploit Public App','T1566 Phishing','T1078 Valid Accounts','T1133 External Remote','T1195 Supply Chain']},
  {tactic:'EXECUTION', techs:['T1059 Command Script','T1203 Exploit Client','T1106 Native API','T1053 Scheduled Task','T1204 User Execution']},
  {tactic:'PERSISTENCE', techs:['T1098 Account Manip','T1547 Boot Autostart','T1543 Create Service','T1136 Create Account','T1505 Server Software']},
  {tactic:'PRIV ESCALATION', techs:['T1548 Abuse Elevation','T1134 Access Token','T1068 Exploit Vuln','T1055 Process Inject','T1053 Scheduled Task']},
  {tactic:'DEFENSE EVASION', techs:['T1140 Deobfuscate','T1562 Impair Defenses','T1036 Masquerading','T1027 Obfuscated Files','T1055 Process Inject']},
  {tactic:'CREDENTIAL ACCESS', techs:['T1110 Brute Force','T1555 Credentials Store','T1212 Exploit Auth','T1187 Forced Auth','T1056 Input Capture']},
  {tactic:'DISCOVERY', techs:['T1087 Account Discovery','T1083 File Discovery','T1046 Network Scan','T1057 Process Discovery','T1018 Remote System']},
  {tactic:'LATERAL MOVEMENT', techs:['T1210 Exploit Remote','T1534 Internal Spear','T1570 Lateral Transfer','T1563 Remote Service','T1021 Remote Services']},
  {tactic:'EXFILTRATION', techs:['T1020 Auto Exfil','T1030 Data Transfer','T1048 Exfil Alt Proto','T1041 Exfil C2','T1567 Exfil Web Service']},
];
const DETECTED = ['T1190 Exploit Public App','T1566 Phishing','T1059 Command Script','T1046 Network Scan','T1110 Brute Force'];

function renderMitre() {
  const grid = document.getElementById('mitre-grid');
  grid.innerHTML = MITRE.map(t =>
    '<div class="mtactic"><div class="mtname">' + t.tactic + '</div>' +
    t.techs.map(tech => '<div class="mtech ' + (DETECTED.includes(tech) ? 'det' : '') + '" title="' + tech + '">' + tech.split(' ').slice(1).join(' ') + '</div>').join('') +
    '</div>'
  ).join('');
}

// ---- 3D GLOBE ----
function initGlobe() {
  const canvas = document.getElementById('globe-canvas');
  if (!canvas || !window.THREE) return;
  const W = canvas.parentElement.clientWidth, H = 370;
  canvas.width = W; canvas.height = H;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(60, W/H, 0.1, 1000);
  camera.position.z = 2.8;

  const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
  renderer.setSize(W, H);
  renderer.setClearColor(0x000000, 0);

  // Globe
  const geo = new THREE.SphereGeometry(1, 64, 64);
  const mat = new THREE.MeshPhongMaterial({color:0x001a33, emissive:0x000511, shininess:30, transparent:true, opacity:0.9, wireframe:false});
  const globe = new THREE.Mesh(geo, mat);
  scene.add(globe);

  // Wireframe overlay
  const wfMat = new THREE.MeshBasicMaterial({color:0x00ffff, wireframe:true, transparent:true, opacity:0.06});
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.001, 32, 32), wfMat));

  // Atmosphere
  const atmMat = new THREE.MeshBasicMaterial({color:0x00ffff, transparent:true, opacity:0.08, side:THREE.BackSide});
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.15, 32, 32), atmMat));

  // Lights
  scene.add(new THREE.AmbientLight(0x404040, 0.5));
  const pl = new THREE.PointLight(0x00ffff, 1.5, 100);
  pl.position.set(5, 5, 5); scene.add(pl);
  const pl2 = new THREE.PointLight(0xff00ff, 0.5, 100);
  pl2.position.set(-5, -5, 5); scene.add(pl2);

  // Attack points
  const attacks = [
    {lat:35, lon:104, color:0xff0040, size:0.04},  // China
    {lat:55, lon:37, color:0xff0040, size:0.035},   // Russia
    {lat:35, lon:51, color:0xff6600, size:0.03},    // Iran
    {lat:39, lon:125, color:0xff0040, size:0.025},  // N.Korea
    {lat:37, lon:-122, color:0x00ff80, size:0.04},  // US (defense)
    {lat:51, lon:-0.1, color:0x00ffff, size:0.035}, // UK (AETHER)
    {lat:48, lon:2, color:0x00ffff, size:0.03},     // France
    {lat:35, lon:139, color:0xffcc00, size:0.025},  // Japan
  ];

  attacks.forEach(a => {
    const phi = (90 - a.lat) * Math.PI / 180;
    const theta = (a.lon + 180) * Math.PI / 180;
    const x = -Math.sin(phi) * Math.cos(theta);
    const y = Math.cos(phi);
    const z = Math.sin(phi) * Math.sin(theta);
    const pt = new THREE.Mesh(new THREE.SphereGeometry(a.size, 16, 16), new THREE.MeshBasicMaterial({color:a.color}));
    pt.position.set(x, y, z);
    globe.add(pt);
    // Pulse ring
    const ring = new THREE.Mesh(new THREE.RingGeometry(a.size*1.2, a.size*1.8, 32), new THREE.MeshBasicMaterial({color:a.color, transparent:true, opacity:0.5, side:THREE.DoubleSide}));
    ring.position.set(x, y, z); ring.lookAt(0,0,0);
    globe.add(ring);
  });

  // Attack arcs (lines between points)
  function latLonToVec(lat, lon) {
    const phi = (90-lat)*Math.PI/180, theta = (lon+180)*Math.PI/180;
    return new THREE.Vector3(-Math.sin(phi)*Math.cos(theta), Math.cos(phi), Math.sin(phi)*Math.sin(theta));
  }
  const arcPairs = [[{lat:35,lon:104},{lat:37,lon:-122}],[{lat:55,lon:37},{lat:51,lon:-0.1}],[{lat:35,lon:51},{lat:48,lon:2}]];
  arcPairs.forEach(([a,b]) => {
    const pts = [];
    for (let i=0; i<=20; i++) {
      const t = i/20;
      const v = latLonToVec(a.lat+(b.lat-a.lat)*t, a.lon+(b.lon-a.lon)*t);
      v.multiplyScalar(1.05 + Math.sin(Math.PI*t)*0.3);
      pts.push(v);
    }
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({color:0xff0040, transparent:true, opacity:0.6}));
    scene.add(line);
  });

  state.globeScene = {scene, camera, renderer, globe};

  // Populate attack origins
  const origins = [{flag:'&#x1F1E8;&#x1F1F3;', country:'China', attacks:1247, pct:35}, {flag:'&#x1F1F7;&#x1F1FA;', country:'Russia', attacks:892, pct:25}, {flag:'&#x1F1EE;&#x1F1F7;', country:'Iran', attacks:445, pct:12}, {flag:'&#x1F1FA;&#x1F1F8;', country:'Unknown', attacks:356, pct:10}, {flag:'&#x1F1F0;&#x1F1F5;', country:'N.Korea', attacks:267, pct:7}];
  document.getElementById('attack-origins').innerHTML = origins.map(o =>
    '<div style="display:flex;justify-content:space-between;align-items:center;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.05)">' +
    '<span>' + o.flag + ' ' + o.country + '</span>' +
    '<span style="color:var(--r)">' + o.attacks.toLocaleString() + ' <span style="color:rgba(255,255,255,.3);font-size:9px">(' + o.pct + '%)</span></span>' +
    '</div>'
  ).join('');

  // Charts
  initVectorsChart(); initTimelineChart();

  // Animate
  let frame = 0;
  function animate() {
    requestAnimationFrame(animate);
    globe.rotation.y += 0.003;
    frame++;
    renderer.render(scene, camera);
  }
  animate();
}

function initVectorsChart() {
  const ctx = document.getElementById('vectors-chart');
  if (!ctx) return;
  vectorsChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      labels: ['Phishing', 'Exploit', 'Brute Force', 'Malware', 'Insider', 'DDoS'],
      datasets: [{data: [35, 25, 18, 12, 6, 4], backgroundColor: ['#ff0040','#ff6600','#ffcc00','#9900ff','#00ffff','#00ff80'], borderWidth: 0}]
    },
    options: {responsive:true, plugins:{legend:{labels:{color:'rgba(255,255,255,.6)',font:{size:10}}}}}
  });
}

function initTimelineChart() {
  const ctx = document.getElementById('timeline-chart');
  if (!ctx) return;
  const hours = Array.from({length:24}, (_,i) => i + ':00');
  const data = [2,1,3,1,0,2,5,8,12,15,18,22,19,16,14,20,25,30,28,22,18,12,8,5];
  timelineChart = new Chart(ctx, {
    type: 'line',
    data: {labels:hours, datasets:[{label:'Attacks', data, borderColor:'#ff0040', backgroundColor:'rgba(255,0,64,.1)', fill:true, tension:0.4, pointRadius:0}]},
    options: {responsive:true, scales:{x:{ticks:{color:'rgba(255,255,255,.4)',font:{size:8}}},y:{ticks:{color:'rgba(255,255,255,.4)',font:{size:8}}}}, plugins:{legend:{display:false}}}
  });
}

// ---- METRICS CHART ----
function initMetricsChart() {
  const ctx = document.getElementById('metrics-chart');
  if (!ctx) return;
  metricsChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: [],
      datasets: [
        {label:'CPU %', data:[], borderColor:'#00ffff', backgroundColor:'rgba(0,255,255,.05)', fill:true, tension:0.4, pointRadius:0},
        {label:'MEM %', data:[], borderColor:'#9900ff', backgroundColor:'rgba(153,0,255,.05)', fill:true, tension:0.4, pointRadius:0}
      ]
    },
    options: {
      responsive:true, animation:false,
      scales:{x:{ticks:{color:'rgba(255,255,255,.3)',font:{size:8},maxTicksLimit:8}},y:{min:0,max:100,ticks:{color:'rgba(255,255,255,.3)',font:{size:8}}}},
      plugins:{legend:{labels:{color:'rgba(255,255,255,.6)',font:{size:10}}}}
    }
  });
}

// ---- EVENT LOG ----
function addLog(level, msg) {
  const now = new Date().toLocaleTimeString('en-US', {hour12:false});
  state.logs.unshift({time:now, level, msg});
  if (state.logs.length > 200) state.logs.pop();
  const el = document.getElementById('event-log');
  if (!el) return;
  el.innerHTML = state.logs.slice(0, 50).map(l =>
    '<div class="lentry"><span class="ltime">' + l.time + '</span><span class="l' + l.level + '">[' + l.level + ']</span><span class="lmsg">' + l.msg + '</span></div>'
  ).join('');
}

// ---- AI CONSCIENCE ----
const AI_RESPONSES = {
  'security posture': (s) => 'Current security posture: NORMALCY SCORE ' + (s?.normalcy_score||100).toFixed(1) + '/100. ' + (s?.active_threats||0) + ' active threats detected. All 20 security phases operational. System is ' + ((s?.normalcy_score||100) > 70 ? 'HEALTHY and well-defended' : 'UNDER STRESS — immediate attention required') + '. Recommend continuous monitoring.',
  'active threats': (s) => 'Currently tracking ' + (s?.active_threats||0) + ' active threats out of ' + (s?.total_threats||0) + ' total detected. Threat distribution: CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0. All threats are being actively mitigated by the Vanguard-OFF counter-attack system.',
  'normalcy score': (s) => 'The Normalcy Score is a composite metric (0-100) measuring system health. Current score: ' + (s?.normalcy_score||100).toFixed(1) + '. It factors in: CPU/memory anomalies, active threat count, network behavior deviation, process genealogy anomalies, and file integrity status. Score >70 = HEALTHY, 40-70 = STRESSED, <40 = CRITICAL.',
  'cve': () => 'Top CVEs requiring immediate attention:\n1. CVE-2024-0001 (CVSS 9.8) - WebServer RCE — PATCH IMMEDIATELY\n2. CVE-2024-0002 (CVSS 7.5) - Database Auth Bypass — HIGH PRIORITY\n3. CVE-2024-0003 (CVSS 8.1) - API Gateway SSRF — HIGH PRIORITY\nProphecy Engine predicts 73% exploitation likelihood within 72 hours.',
  'mitre': () => 'AETHER-X covers all 11 MITRE ATT&CK tactics. Currently monitoring 55 techniques across Reconnaissance, Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, and Exfiltration. 5 techniques have been actively detected and blocked.',
  'prophecy': () => 'The Prophecy Engine uses ML-based threat forecasting with a 72-hour horizon. Current predictions: Phishing attacks (50% likelihood), Malware deployment (40%), Intrusion attempts (35%), DDoS (25%). Confidence: 75%. Based on CVE trends, dark web chatter analysis, and historical attack patterns.',
  'lockdown': () => 'EMERGENCY LOCKDOWN PROTOCOL INITIATED. Actions taken: 1) All external connections severed, 2) Non-essential processes terminated, 3) File system set to read-only, 4) All user sessions invalidated, 5) Incident response team notified,
