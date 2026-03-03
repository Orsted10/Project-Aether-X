#!/usr/bin/env python3
"""Generate AETHER-X War Room Dashboard"""
import os
os.makedirs("aether_core/warroom/templates", exist_ok=True)
OUT = "aether_core/warroom/templates/index.html"

def w(f, s):
    f.write(s)

with open(OUT, "w", encoding="utf-8") as f:
    # HEAD
    w(f, '<!DOCTYPE html>\n<html lang="en">\n<head>\n')
    w(f, '<meta charset="UTF-8">\n')
    w(f, '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n')
    w(f, '<title>AETHER-X | Ultimate Security Command Center</title>\n')
    w(f, '<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&display=swap" rel="stylesheet">\n')
    w(f, '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>\n')
    w(f, '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>\n')
    w(f, '<style>\n')

    # CSS
    css_lines = [
        ":root{--c:#00ffff;--cd:rgba(0,255,255,.22);--r:#ff0040;--g:#00ff80;--o:#ff6600;--y:#ffcc00;--p:#9900ff;--bg:#050510;--card:rgba(0,15,30,.9);--bdr:rgba(0,255,255,.18)}",
        "*{margin:0;padding:0;box-sizing:border-box}",
        "body{background:var(--bg);color:#c0d8e8;font-family:'Share Tech Mono',monospace;overflow-x:hidden}",
        "body::before{content:'';position:fixed;inset:0;pointer-events:none;z-index:0;background-image:linear-gradient(rgba(0,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(0,255,255,.025) 1px,transparent 1px);background-size:40px 40px}",
        "body::after{content:'';position:fixed;inset:0;pointer-events:none;z-index:9998;background:repeating-linear-gradient(0deg,rgba(0,0,0,.07),rgba(0,0,0,.07) 1px,transparent 1px,transparent 3px)}",
        ".app{position:relative;z-index:1;display:flex;flex-direction:column;min-height:100vh}",
        ".header{background:linear-gradient(90deg,rgba(0,5,20,.98),rgba(0,20,40,.95));border-bottom:1px solid var(--cd);padding:10px 20px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100;box-shadow:0 0 30px rgba(0,255,255,.08)}",
        ".logo{display:flex;align-items:center;gap:14px}",
        ".logo-icon{font-size:32px;animation:glow 2s infinite}",
        "@keyframes glow{0%,100%{filter:drop-shadow(0 0 8px var(--c))}50%{filter:drop-shadow(0 0 22px var(--c))}}",
        ".logo h1{font-family:'Orbitron',sans-serif;font-size:20px;font-weight:900;color:var(--c);letter-spacing:4px;text-shadow:0 0 20px var(--c)}",
        ".logo p{font-size:9px;color:rgba(0,255,255,.45);letter-spacing:1.5px;margin-top:2px}",
        ".hstatus{display:flex;gap:20px;align-items:center}",
        ".spill{display:flex;align-items:center;gap:7px;background:rgba(0,255,128,.08);border:1px solid rgba(0,255,128,.25);border-radius:20px;padding:4px 12px;font-size:11px}",
        ".sdot{width:8px;height:8px;border-radius:50%;background:var(--g);box-shadow:0 0 8px var(--g);animation:blink 1s infinite}",
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}",
        ".htime{font-family:'Orbitron',sans-serif;font-size:13px;color:var(--c);text-shadow:0 0 10px var(--c)}",
        ".nav{display:flex;background:rgba(0,10,20,.9);border-bottom:1px solid var(--bdr);padding:0 20px;gap:2px;overflow-x:auto}",
        ".ntab{padding:10px 18px;font-size:10px;letter-spacing:1px;color:rgba(0,255,255,.45);cursor:pointer;border-bottom:2px solid transparent;transition:all .2s;white-space:nowrap;font-family:'Orbitron',sans-serif}",
        ".ntab:hover{color:var(--c)}",
        ".ntab.active{color:var(--c);border-bottom-color:var(--c);text-shadow:0 0 10px var(--c)}",
        ".main{flex:1;padding:14px;display:flex;flex-direction:column;gap:14px}",
        ".card{background:var(--card);border:1px solid var(--bdr);border-radius:8px;padding:14px;backdrop-filter:blur(10px);position:relative;overflow:hidden}",
        ".card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,var(--c),transparent);opacity:.4}",
        ".ctitle{font-family:'Orbitron',sans-serif;font-size:10px;letter-spacing:2px;color:var(--c);margin-bottom:12px;display:flex;align-items:center;gap:8px}",
        ".g4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}",
        ".g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}",
        ".g2{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}",
        ".g21{display:grid;grid-template-columns:2fr 1fr;gap:12px}",
        "@media(max-width:1100px){.g4{grid-template-columns:repeat(2,1fr)}.g21{grid-template-columns:1fr}}",
        "@media(max-width:700px){.g4,.g3,.g2{grid-template-columns:1fr}}",
        ".mc{background:linear-gradient(135deg,rgba(0,20,40,.9),rgba(0,40,60,.7));border:1px solid var(--bdr);border-radius:8px;padding:14px;position:relative;overflow:hidden;transition:all .3s}",
        ".mc:hover{border-color:var(--c);box-shadow:0 0 18px rgba(0,255,255,.1);transform:translateY(-2px)}",
        ".mc::after{content:'';position:absolute;bottom:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--c),transparent)}",
        ".micon{font-size:22px;margin-bottom:6px}",
        ".mval{font-family:'Orbitron',sans-serif;font-size:26px;font-weight:700;color:#fff}",
        ".mlbl{font-size:9px;color:rgba(0,255,255,.6);letter-spacing:1px;margin-top:3px}",
        ".msub{font-size:9px;color:rgba(255,255,255,.3);margin-top:2px}",
        ".mbar{height:3px;background:rgba(255,255,255,.08);border-radius:2px;margin-top:8px;overflow:hidden}",
        ".mbfill{height:100%;border-radius:2px;transition:width .5s ease}",
        ".tab-content{display:none}",
        ".tab-content.active{display:flex;flex-direction:column;gap:14px}",
        ".threat-item{display:flex;align-items:flex-start;gap:10px;padding:9px;background:rgba(0,0,0,.3);border-radius:6px;border-left:3px solid var(--r);margin-bottom:7px;animation:slin .3s ease}",
        "@keyframes slin{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:translateX(0)}}",
        ".threat-item.HIGH{border-left-color:var(--o)}.threat-item.MEDIUM{border-left-color:var(--y)}.threat-item.LOW{border-left-color:var(--g)}.threat-item.INFO{border-left-color:var(--c)}",
        ".tbadge{font-size:8px;padding:2px 6px;border-radius:3px;font-weight:bold;white-space:nowrap}",
        ".bCRITICAL{background:rgba(255,0,64,.2);color:var(--r);border:1px solid var(--r)}",
        ".bHIGH{background:rgba(255,102,0,.2);color:var(--o);border:1px solid var(--o)}",
        ".bMEDIUM{background:rgba(255,204,0,.2);color:var(--y);border:1px solid var(--y)}",
        ".bLOW{background:rgba(0,255,128,.2);color:var(--g);border:1px solid var(--g)}",
        ".bINFO{background:rgba(0,255,255,.2);color:var(--c);border:1px solid var(--c)}",
        ".phase-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}",
        "@media(max-width:900px){.phase-grid{grid-template-columns:repeat(4,1fr)}}",
        ".pi{background:rgba(0,255,128,.05);border:1px solid rgba(0,255,128,.2);border-radius:6px;padding:10px 6px;text-align:center;transition:all .3s;cursor:pointer}",
        ".pi:hover{background:rgba(0,255,128,.1);border-color:var(--g);transform:scale(1.05)}",
        ".pi.off{background:rgba(255,0,64,.04);border-color:rgba(255,0,64,.18)}",
        ".pnum{font-family:'Orbitron',sans-serif;font-size:15px;font-weight:700;color:var(--g)}",
        ".pi.off .pnum{color:rgba(255,0,64,.55)}",
        ".pname{font-size:7px;color:rgba(255,255,255,.45);margin-top:3px}",
        ".elog{height:220px;overflow-y:auto;font-size:11px;line-height:1.9}",
        ".lentry{display:flex;gap:8px;padding:2px 0;border-bottom:1px solid rgba(255,255,255,.03)}",
        ".ltime{color:rgba(0,255,255,.4);white-space:nowrap}",
        ".lINFO{color:var(--c)}.lWARN{color:var(--y)}.lERR{color:var(--r)}.lOK{color:var(--g)}",
        ".lmsg{color:rgba(255,255,255,.65)}",
        ".mitre-wrap{overflow-x:auto;padding-bottom:8px}",
        ".mitre-grid{display:grid;grid-template-columns:repeat(11,1fr);gap:4px;font-size:8px;min-width:900px}",
        ".mtactic{background:rgba(0,80,180,.18);border:1px solid rgba(0,100,200,.35);border-radius:4px;padding:6px 4px}",
        ".mtname{font-size:7px;color:rgba(100,180,255,.8);text-align:center;margin-bottom:4px;font-weight:bold}",
        ".mtech{background:rgba(0,50,100,.4);border-radius:2px;padding:2px 3px;margin-bottom:2px;font-size:7px;color:rgba(255,255,255,.45);cursor:pointer;transition:all .2s}",
        ".mtech:hover{background:rgba(0,100,200,.4);color:#fff}",
        ".mtech.det{background:rgba(255,0,64,.28);color:var(--r);border:1px solid rgba(255,0,64,.4)}",
        ".chat-box{display:flex;flex-direction:column;height:360px}",
        ".chat-msgs{flex:1;overflow-y:auto;padding:8px;display:flex;flex-direction:column;gap:8px}",
        ".cmsg{max-width:85%;padding:8px 12px;border-radius:8px;font-size:12px;line-height:1.5;animation:fin .3s ease}",
        "@keyframes fin{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}",
        ".cmsg.user{align-self:flex-end;background:rgba(0,100,200,.3);border:1px solid rgba(0,100,200,.4);color:#fff}",
        ".cmsg.ai{align-self:flex-start;background:rgba(0,255,255,.05);border:1px solid rgba(0,255,255,.2);color:#c0d8e8}",
        ".ailbl{font-size:9px;color:var(--c);margin-bottom:4px;font-family:'Orbitron',sans-serif}",
        ".cinput-row{display:flex;gap:8px;padding:8px;border-top:1px solid var(--bdr)}",
        ".cinput{flex:1;background:rgba(0,0,0,.5);border:1px solid var(--bdr);border-radius:6px;padding:8px 12px;color:#fff;font-family:'Share Tech Mono',monospace;font-size:12px;outline:none}",
        ".cinput:focus{border-color:var(--c)}",
        ".csend{background:rgba(0,255,255,.1);border:1px solid var(--cd);color:var(--c);padding:8px 16px;border-radius:6px;cursor:pointer;font-family:'Orbitron',sans-serif;font-size:10px}",
        ".csend:hover{background:rgba(0,255,255,.2)}",
        ".abtn{padding:9px 18px;border-radius:6px;font-family:'Orbitron',sans-serif;font-size:10px;letter-spacing:1px;cursor:pointer;transition:all .2s;border:1px solid}",
        ".bred{background:rgba(255,0,64,.12);border-color:var(--r);color:var(--r)}",
        ".bred:hover{background:rgba(255,0,64,.28);box-shadow:0 0 14px rgba(255,0,64,.3)}",
        ".bgrn{background:rgba(0,255,128,.08);border-color:var(--g);color:var(--g)}",
        ".bgrn:hover{background:rgba(0,255,128,.2)}",
        ".byel{background:rgba(255,204,0,.08);border-color:var(--y);color:var(--y)}",
        ".byel:hover{background:rgba(255,204,0,.2)}",
        ".bcyn{background:rgba(0,255,255,.08);border-color:var(--c);color:var(--c)}",
        ".bcyn:hover{background:rgba(0,255,255,.2)}",
        ".typing{display:flex;gap:4px;padding:8px 12px;align-self:flex-start}",
        ".tdot{width:6px;height:6px;border-radius:50%;background:var(--c);animation:typ 1.2s infinite}",
        ".tdot:nth-child(2){animation-delay:.2s}.tdot:nth-child(3){animation-delay:.4s}",
        "@keyframes typ{0%,60%,100%{transform:translateY(0);opacity:.4}30%{transform:translateY(-6px);opacity:1}}",
        "::-webkit-scrollbar{width:6px;height:6px}",
        "::-webkit-scrollbar-track{background:rgba(0,0,0,.3)}",
        "::-webkit-scrollbar-thumb{background:var(--cd);border-radius:3px}",
        ".intel-item{padding:10px;background:rgba(0,0,0,.3);border-radius:6px;border-left:3px solid var(--p);margin-bottom:8px}",
        ".intel-title{font-size:12px;color:#fff;margin-bottom:4px}",
        ".intel-meta{font-size:10px;color:rgba(255,255,255,.4)}",
        "#globe-canvas{width:100%;height:370px;display:block}",
    ]
    for line in css_lines:
        w(f, line + "\n")
    w(f, "</style>\n</head>\n<body>\n<div class=\"app\">\n")

    # HEADER
    w(f, """<header class="header">
  <div class="logo">
    <div class="logo-icon">&#x1F6E1;&#xFE0F;</div>
    <div><h1>AETHER-X</h1><p>AUTONOMOUS EVOLVED THREAT HOLISTIC EVALUATION &amp; RESPONSE EXTREME</p></div>
  </div>
  <div class="hstatus">
    <div class="spill"><div class="sdot"></div><span id="sys-mode">ACTIVE</span></div>
    <div style="text-align:right">
      <div class="htime" id="clock">--:--:--</div>
      <div style="font-size:9px;color:rgba(0,255,255,.4)" id="uptime-disp">UPTIME: --</div>
    </div>
  </div>
</header>\n""")

    # NAV
    tabs = [
        ("overview", "&#x26A1; OVERVIEW"),
        ("globe", "&#x1F30D; THREAT GLOBE"),
        ("threats", "&#x26A0;&#xFE0F; THREATS"),
        ("phases", "&#x1F52C; PHASES"),
        ("mitre", "&#x1F3AF; MITRE ATT&amp;CK"),
        ("ai", "&#x1F916; AI CONSCIENCE"),
        ("intel", "&#x1F52E; THREAT INTEL"),
        ("logs", "&#x1F4CB; EVENT LOG"),
    ]
    w(f, '<nav class="nav">\n')
    for i, (tid, label) in enumerate(tabs):
        active = ' active' if i == 0 else ''
        w(f, f'  <div class="ntab{active}" onclick="switchTab(\'{tid}\')">{label}</div>\n')
    w(f, '</nav>\n<main class="main">\n')

    # OVERVIEW TAB
    w(f, '<div id="tab-overview" class="tab-content active">\n')
    w(f, """  <div class="g4">
    <div class="mc"><div class="micon">&#x1F9E0;</div><div class="mval" id="m-normalcy" style="color:var(--g)">100.0</div><div class="mlbl">NORMALCY SCORE</div><div class="msub">/ 100 &mdash; System Health</div><div class="mbar"><div class="mbfill" id="bar-normalcy" style="width:100%;background:var(--g)"></div></div></div>
    <div class="mc"><div class="micon">&#x26A0;&#xFE0F;</div><div class="mval" id="m-threats" style="color:var(--r)">0</div><div class="mlbl">ACTIVE THREATS</div><div class="msub" id="m-threats-total">Total: 0</div><div class="mbar"><div class="mbfill" id="bar-threats" style="width:0%;background:var(--r)"></div></div></div>
    <div class="mc"><div class="micon">&#x1F4BB;</div><div class="mval" id="m-cpu" style="color:var(--c)">0%</div><div class="mlbl">CPU UTILIZATION</div><div class="msub">System Load</div><div class="mbar"><div class="mbfill" id="bar-cpu" style="width:0%;background:var(--c)"></div></div></div>
    <div class="mc"><div class="micon">&#x1F9EC;</div><div class="mval" id="m-mem" style="color:var(--p)">0%</div><div class="mlbl">MEMORY USAGE</div><div class="msub">RAM Utilization</div><div class="mbar"><div class="mbfill" id="bar-mem" style="width:0%;background:var(--p)"></div></div></div>
  </div>
  <div class="g21">
    <div class="card"><div class="ctitle">&#x1F4CA; REAL-TIME SYSTEM METRICS</div><canvas id="metrics-chart" height="110"></canvas></div>
    <div class="card"><div class="ctitle">&#x1F916; SUBSYSTEMS STATUS</div><div id="subsystems-list" style="display:flex;flex-direction:column;gap:6px;max-height:200px;overflow-y:auto"></div></div>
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
</div>\n""")

    # GLOBE TAB
    w(f, '<div id="tab-globe" class="tab-content">\n')
    w(f, """  <div class="card">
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
</div>\n""")

    # THREATS TAB
    w(f, '<div id="tab-threats" class="tab-content">\n')
    w(f, """  <div class="g4">
    <div class="mc"><div class="micon">&#x1F534;</div><div class="mval" id="t-critical" style="color:var(--r)">0</div><div class="mlbl">CRITICAL</div></div>
    <div class="mc"><div class="micon">&#x1F7E0;</div><div class="mval" id="t-high" style="color:var(--o)">0</div><div class="mlbl">HIGH</div></div>
    <div class="mc"><div class="micon">&#x1F7E1;</div><div class="mval" id="t-medium" style="color:var(--y)">0</div><div class="mlbl">MEDIUM</div></div>
    <div class="mc"><div class="micon">&#x1F7E2;</div><div class="mval" id="t-low" style="color:var(--g)">0</div><div class="mlbl">LOW / INFO</div></div>
  </div>
  <div class="card"><div class="ctitle">&#x26A0;&#xFE0F; ALL THREATS &mdash; LIVE FEED</div><div id="all-threats" style="max-height:500px;overflow-y:auto"></div></div>
</div>\n""")

    # PHASES TAB
    w(f, '<div id="tab-phases" class="tab-content">\n')
    w(f, '  <div class="card"><div class="ctitle">&#x1F52C; 20-PHASE SECURITY ARCHITECTURE</div><div class="phase-grid" id="phase-grid"></div></div>\n')
    w(f, '  <div class="card" id="phase-detail" style="display:none"><div class="ctitle" id="phase-detail-title">PHASE DETAIL</div><div id="phase-detail-body" style="font-size:12px;line-height:1.8;color:rgba(255,255,255,.7)"></div></div>\n')
    w(f, '</div>\n')

    # MITRE TAB
    w(f, '<div id="tab-mitre" class="tab-content">\n')
    w(f, '  <div class="card"><div class="ctitle">&#x1F3AF; MITRE ATT&amp;CK FRAMEWORK &mdash; COVERAGE MAP</div><div class="mitre-wrap"><div class="mitre-grid" id="mitre-grid"></div></div><div style="margin-top:10px;font-size:10px;display:flex;gap:16px"><span style="color:rgba(255,255,255,.4)">&#x25A0; Monitored</span><span style="color:var(--r)">&#x25A0; Detected Active</span></div></div>\n')
    w(f, '</div>\n')

    # AI CONSCIENCE TAB
    w(f, '<div id="tab-ai" class="tab-content">\n')
    w(f, """  <div class="card">
    <div class="ctitle">&#x1F916; AETHER-X AI CONSCIENCE &mdash; INTERACTIVE SECURITY ADVISOR</div>
    <div class="chat-box">
      <div class="chat-msgs" id="chat-msgs">
        <div class="cmsg ai">
          <div class="ailbl">&#x1F916; AETHER-X SINGULARITY CORE</div>
          I am the AETHER-X Core Singularity. I am fully autonomous and manage 19 operational security layers. I protect this system 24/7. I observe everything, trust nothing, and strike back intelligently. Ask me anything about your security posture, active threats, CVEs, or system status.
        </div>
      </div>
      <div class="cinput-row">
        <input class="cinput" id="chat-input" placeholder="Ask AETHER-X anything... e.g. 'What is our security posture?'" onkeydown="if(event.key==='Enter')sendChat()">
        <button class="csend" onclick="sendChat()">SEND</button>
      </div>
    </div>
    <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What is our current security posture?')">Security Posture</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What threats are active right now?')">Active Threats</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What is the normalcy score?')">Normalcy Score</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('What are the top CVEs I should patch?')">Top CVEs</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('Explain the MITRE ATT&CK coverage of AETHER-X')">MITRE Coverage</button>
      <button class="abtn bcyn" style="font-size:9px;padding:6px 12px" onclick="quickAsk('How does the Prophecy Engine predict threats?')">Prophecy Engine</button>
      <button class="abtn bred" style="font-size:9px;padding:6px 12px" onclick="quickAsk('Initiate emergency lockdown and explain what happens')">Emergency Lockdown</button>
    </div>
  </div>
</div>\n""")

    # THREAT INTEL TAB
    w(f, '<div id="tab
