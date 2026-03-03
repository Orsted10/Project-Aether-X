#!/usr/bin/env python3
import os
p = "aether_core/warroom/templates/index.html"
with open(p, "a", encoding="utf-8") as f:
    f.write("""<header class="header">
  <div class="logo"><div class="logo-icon">&#x1F6E1;&#xFE0F;</div>
    <div><h1>AETHER-X</h1><p>AUTONOMOUS EVOLVED THREAT HOLISTIC EVALUATION &amp; RESPONSE EXTREME</p></div>
  </div>
  <div class="hstatus">
    <div class="spill"><div class="sdot"></div><span id="sys-mode">ACTIVE</span></div>
    <div style="text-align:right"><div class="htime" id="clock">--:--:--</div>
      <div style="font-size:9px;color:rgba(0,255,255,.4)" id="uptime-disp">UPTIME: --</div></div>
  </div>
</header>
<nav class="nav">
  <div class="ntab active" onclick="switchTab('overview')">&#x26A1; OVERVIEW</div>
  <div class="ntab" onclick="switchTab('globe')">&#x1F30D; THREAT GLOBE</div>
  <div class="ntab" onclick="switchTab('threats')">&#x26A0;&#xFE0F; THREATS</div>
  <div class="ntab" onclick="switchTab('phases')">&#x1F52C; PHASES</div>
  <div class="ntab" onclick="switchTab('mitre')">&#x1F3AF; MITRE ATT&amp;CK</div>
  <div class="ntab" onclick="switchTab('ai')">&#x1F916; AI CONSCIENCE</div>
  <div class="ntab" onclick="switchTab('intel')">&#x1F52E; THREAT INTEL</div>
  <div class="ntab" onclick="switchTab('logs')">&#x1F4CB; EVENT LOG</div>
</nav>
<main class="main">
<div id="tab-overview" class="tab-content active">
  <div class="g4">
    <div class="mc"><div class="micon">&#x1F9E0;</div><div class="mval" id="m-normalcy" style="color:var(--g)">100.0</div><div class="mlbl">NORMALCY SCORE</div><div class="msub">/ 100</div><div class="mbar"><div class="mbfill" id="bar-normalcy" style="width:100%;background:var(--g)"></div></div></div>
    <div class="mc"><div class="micon">&#x26A0;&#xFE0F;</div><div class="mval" id="m-threats" style="color:var(--r)">0</div><div class="mlbl">ACTIVE THREATS</div><div class="msub" id="m-threats-total">Total: 0</div><div class="mbar"><div class="mbfill" id="bar-threats" style="width:0%;background:var(--r)"></div></div></div>
    <div class="mc"><div class="micon">&#x1F4BB;</div><div class="mval" id="m-cpu" style="color:var(--c)">0%</div><div class="mlbl">CPU UTILIZATION</div><div class="msub">System Load</div><div class="mbar"><div class="mbfill" id="bar-cpu" style="width:0%;background:var(--c)"></div></div></div>
    <div class="mc"><div class="micon">&#x1F9EC;</div><div class="mval" id="m-mem" style="color:var(--p)">0%</div><div class="mlbl">MEMORY USAGE</div><div class="msub">RAM</div><div class="mbar"><div class="mbfill" id="bar-mem" style="width:0%;background:var(--p)"></div></div></div>
  </div>
  <div class="g21">
    <div class="card"><div class="ctitle">&#x1F4CA; REAL-TIME METRICS</div><canvas id="metrics-chart" height="110"></canvas></div>
    <div class="card"><div class="ctitle">&#x1F916; SUBSYSTEMS</div><div id="subsystems-list" style="display:flex;flex-direction:column;gap:6px;max-height:200px;overflow-y:auto"></div></div>
  </div>
  <div class="g21">
    <div class="card"><div class="ctitle">&#x26A0;&#xFE0F; RECENT THREATS</div><div id="overview-threats" style="max-height:220px;overflow-y:auto"></div></div>
    <div class="card"><div class="ctitle">&#x26A1; QUICK ACTIONS</div>
      <div style="display:flex;flex-direction:column;gap:10px">
        <button class="abtn bred" onclick="doAction('lockdown')">&#x1F512; EMERGENCY LOCKDOWN</button>
        <button class="abtn bgrn" onclick="doAction('active')">&#x2705; ACTIVE MODE</button>
        <button class="abtn byel" onclick="doAction('passthrough')">&#x26A0;&#xFE0F; PASSTHROUGH MODE</button>
        <button class="abtn bcyn" onclick="doAction('scan')">&#x1F50D; FULL SYSTEM SCAN</button>
        <button class="abtn bcyn" onclick="doAction('report')">&#x1F4CB; GENERATE REPORT</button>
      </div>
    </div>
  </div>
</div>
<div id="tab-globe" class="tab-content">
  <div class="card">
    <div class="ctitle">&#x1F30D; GLOBAL THREAT MAP &mdash; LIVE ATTACK VISUALIZATION</div>
    <canvas id="globe-canvas"></canvas>
    <div style="display:flex;gap:20px;margin-top:10px;font-size:10px;flex-wrap:wrap">
      <span style="color:var(--r)">&#x25CF; Attack Origin</span>
      <span style="color:var(--g)">&#x25CF; Defense Node</span>
      <span style="color:var(--c)">&#x25CF; AETHER-X Node</span>
      <span style="color:var(--y)">&#x25CF; Threat Actor</span>
    </div>
  </div>
  <div class="g3">
    <div class="card"><div class="ctitle">&#x1F30E; TOP ATTACK ORIGINS</div><div id="attack-origins" style="font-size:11px;line-height:2"></div></div>
    <div class="card"><div class="ctitle">&#x1F4E1; ATTACK VECTORS</div><canvas id="vectors-chart" height="160"></canvas></div>
    <div class="card"><div class="ctitle">&#x23F1; ATTACK TIMELINE (24H)</div><canvas id="timeline-chart" height="160"></canvas></div>
  </div>
</div>
<div id="tab-threats" class="tab-content">
  <div class="g4">
    <div class="mc"><div class="micon">&#x1F534;</div><div class="mval" id="t-critical" style="color:var(--r)">0</div><div class="mlbl">CRITICAL</div></div>
    <div class="mc"><div class="micon">&#x1F7E0;</div><div class="mval" id="t-high" style="color:var(--o)">0</div><div class="mlbl">HIGH</div></div>
    <div class="mc"><div class="micon">&#x1F7E1;</div><div class="mval" id="t-medium" style="color:var(--y)">0</div><div class="mlbl">MEDIUM</div></div>
    <div class="mc"><div class="micon">&#x1F7E2;</div><div class="mval" id="t-low" style="color:var(--g)">0</div><div class="mlbl">LOW / INFO</div></div>
  </div>
  <div class="card"><div class="ctitle">&#x26A0;&#xFE0F; ALL THREATS &mdash; LIVE FEED</div><div id="all-threats" style="max-height:500px;overflow-y:auto"></div></div>
</div>
<div id="tab-phases" class="tab-content">
  <div class="card"><div class="ctitle">&#x1F52C; 20-PHASE SECURITY ARCHITECTURE</div><div class="phase-grid" id="phase-grid"></div></div>
  <div class="card" id="phase-detail" style="display:none"><div class="ctitle" id="phase-detail-title">PHASE DETAIL</div><div id="phase-detail-body" style="font-size:12px;line-height:1.8;color:rgba(255,255,255,.7)"></div></div>
</div>
<div id="tab-mitre" class="tab-content">
  <div class="card"><div class="ctitle">&#x1F3AF; MITRE ATT&amp;CK FRAMEWORK &mdash; COVERAGE MAP</div>
    <div class="mitre-wrap"><div class="mitre-grid" id="mitre-grid"></div></div>
    <div style="margin-top:10px;font-size:10px;display:flex;gap:16px"><span style="color:rgba(255,255,255,.4)">&#x25A0; Monitored</span><span style="color:var(--r)">&#x25A0; Detected Active</span></div>
  </div>
</div>
<div id="tab-ai" class="tab-content">
  <div class="card">
    <div class="ctitle">&#x1F916; AETHER-X AI CONSCIENCE &mdash; INTERACTIVE SECURITY ADVISOR</div>
    <div class="chat-box">
      <div class="chat-msgs" id="chat-msgs">
        <div class="cmsg ai"><div class="ailbl">&#x1F916; AETHER-X SINGULARITY CORE</div>I am the AETHER-X Core Singularity. I manage 19 operational security layers. I observe everything, trust nothing, and strike back intelligently. Ask me anything about your security posture, active threats, CVEs, or system status.</div>
      </div>
      <div class="cinput-row">
        <input class="cinput" id="chat-input" placeholder="Ask AETHER-X anything..." onkeydown="if(event.key==='Enter')sendChat()">
        <button class="csend" onclick="sendChat()">SEND</button>
      </div>
    </div>
    <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What is our current security posture?')">Security Posture</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What threats are active right now?')">Active Threats</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What is the normalcy score and what does it mean?')">Normalcy Score</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What are the top CVEs I should patch right now?')">Top CVEs</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('Explain the MITRE ATT&CK coverage of AETHER-X')">MITRE Coverage</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('How does the Prophecy Engine predict future threats?')">Prophecy Engine</button>
      <button class="abtn bred" style="font-size:9px;padding:6px 12px" onclick="quickAsk('Initiate emergency lockdown and explain what happens')">Emergency Lockdown</button>
    </div>
  </div>
</div>
<div id="tab-intel" class="tab-content">
  <div class="g3">
    <div class="mc"><div class="micon">&#x1F4CB;</div><div class="mval" id="i-cves" style="color:var(--r)">3</div><div class="mlbl">CVEs TRACKED</div></div>
    <div class="mc"><div class="micon">&#x1F3AF;</div><div class="mval" id="i-actors" style="color:var(--o)">12</div><div class="mlbl">THREAT ACTORS</div></div>
    <div class="mc"><div class="micon">&#x1F4E1;</div><div class="mval" id="i-iocs" style="color:var(--y)">47</div><div class="mlbl">IOCs TRACKED</div></div>
  </div>
  <div class="g2">
    <div class="card"><div class="ctitle">&#x1F4CB; RECENT CVEs</div><div id="cve-list" style="max-height:300px;overflow-y:auto"></div></div>
    <div class="card"><div class="ctitle">&#x1F52E; THREAT FORECAST</div><div id="forecast-list" style="max-height:300px;overflow-y:auto"></div></div>
  </div>
</div>
<div id="tab-logs" class="tab-content">
  <div class="card"><div class="ctitle">&#x1F4CB; LIVE EVENT LOG &mdash; AETHER-X ACTIVITY STREAM</div><div class="elog" id="event-log"></div></div>
  <div class="g2">
    <div class="card"><div class="ctitle">&#x1F4CA; EVENT STATISTICS</div><canvas id="events-chart" height="150"></canvas></div>
    <div class="card"><div class="ctitle">&#x1F6E1;&#xFE0F; DEFENSE ACTIONS</div><div id="defense-actions" style="font-size:11px;line-height:2;max-height:200px;overflow-y:auto"></div></div>
  </div>
</div>
</main>
""")
print("d2.py done:", os.path.getsize(p), "bytes")
