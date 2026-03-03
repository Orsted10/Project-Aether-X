let sigChart;
function fmt(ts) {
  try { return new Date(ts).toLocaleString(); } catch { return ts; }
}
async function fetchJSON(url) {
  const r = await fetch(url, {cache: 'no-store'});
  return await r.json();
}
function setText(id, v) {
  const el = document.getElementById(id);
  if (el) el.textContent = v;
}
function renderExpiring(data) {
  const tb = document.getElementById('expiringTable');
  if (!tb) return;
  tb.innerHTML = '';
  data.slice(0, 20).forEach(it => {
    const tr = document.createElement('tr');
    const ip = document.createElement('td');
    ip.textContent = it.ip;
    const ex = document.createElement('td');
    ex.textContent = fmt(it.expires_at);
    tr.appendChild(ip);
    tr.appendChild(ex);
    tb.appendChild(tr);
  });
}
function renderSummaries(list) {
  const tb = document.getElementById('summaryTable');
  if (!tb) return;
  tb.innerHTML = '';
  list.forEach(e => {
    const tr = document.createElement('tr');
    const t1 = document.createElement('td');
    t1.textContent = fmt(e.timestamp || '');
    const t2 = document.createElement('td');
    t2.textContent = e.reason || '';
    const t3 = document.createElement('td');
    t3.textContent = e.signature || '';
    const t4 = document.createElement('td');
    t4.textContent = e.source || '';
    const t5 = document.createElement('td');
    t5.textContent = e.count || '';
    tr.append(t1, t2, t3, t4, t5);
    tb.appendChild(tr);
  });
}
function buildSigChart(summary) {
  const ctx = document.getElementById('sigChart');
  if (!ctx) return;
  const bySig = (summary.counts && summary.counts.by_signature) || [];
  const labels = bySig.map(x => x[0]);
  const data = bySig.map(x => x[1]);
  if (sigChart) sigChart.destroy();
  sigChart = new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Counts',
        data: data,
        backgroundColor: '#3ba0ff'
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: '#8b93a7' } },
        y: { ticks: { color: '#8b93a7' }, beginAtZero: true }
      }
    }
  });
}
function accumulatePolicyHits(obj) {
  let sum = 0;
  for (const k in obj) sum += obj[k];
  return sum;
}
async function refresh() {
  try {
    const net = await fetchJSON('/api/network');
    setText('blockedCount', (net.blocked_ips && net.blocked_ips.length) || net.blocked || 0);
    setText('threatsCount', net.suspicious || net.threats || 0);
    setText('reputationSize', (net.reputation_size !== undefined ? net.reputation_size : 0));
    setText('rateInfo', `${net.rate_limit || '-'} / ${net.rate_window || '-'}`);
  } catch {}
  try {
    const pol = await fetchJSON('/api/network/policies');
    setText('policyHits', accumulatePolicyHits(pol.hits || {}));
  } catch {}
  try {
    const exp = await fetchJSON('/api/network/blocks/expiring');
    renderExpiring(exp || []);
  } catch {}
  try {
    const sums = await fetchJSON('/api/network/alerts/summary');
    renderSummaries(sums || []);
    const win = (sums || []).find(x => x.reason === 'suricata_window_summary');
    if (win && win.window_seconds) {
      setText('windowInfo', `${win.window_seconds}s window`);
      buildSigChart(win);
    }
  } catch {}
}
document.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('refreshBtn');
  if (btn) btn.addEventListener('click', e => { e.preventDefault(); refresh(); });
  refresh();
  setInterval(refresh, 5000);
});
