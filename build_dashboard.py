"""Build the AETHER-X War Room dashboard HTML file"""
import os

html = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AETHER-X | Ultimate Security Command Center</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
:root{--c:#00ffff;--cd:rgba(0,255,255,.22);--r:#ff0040;--g:#00ff80;--o:#ff6600;--y:#ffcc00;--bg:#050510;--card:rgba(0,15,30,.9);--bdr:rgba(0,255,255,.18)}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:#c0d8e8;font-family:'Share Tech Mono',monospace;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;pointer-events:none;z-index:0;background-image:linear-gradient(rgba(0,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(0,255,255,.025) 1px,transparent 1px);background-size:40px 40px}
body::after{content:'';position:fixed;inset:0;pointer-events:none;z-index:9998;background:repeating-linear-gradient(0deg,rgba(0,0,0,.07),rgba(0,0,0,.07) 1px,transparent 1px,transparent 3px)}
.app{position:relative;z-index:1;display:flex;flex-direction:column;min-height:100vh}
.header{background:linear-gradient(90deg,rgba(0,5,20,.98),rgba(0,20,40,.95));border-bottom:1px solid var(--cd);padding:10px 20px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100;box-shadow:0 0 30px rgba(0,255,255,.08)}
.logo{display:flex;align-items:center;gap:14px}
.logo-icon{font-size:32px;animation:glow 2s infinite}
@keyframes glow{0%,100%{filter:drop-shadow(0 0 8px var(--c))}50%{filter:drop-shadow(0 0 22px var(--c))}}
.logo h1{font-family:'Orbitron',sans-serif;font-size:20px;font-weight:900;color:var(--c);letter-spacing:4px;text-shadow:0 0 20px var(--c)}
.logo p{font-size:9px;color:rgba(0,255,255,.45);letter-spacing:1.5px;margin-top:2px}
.hstatus{display:flex;gap:20px;align-items:center}
.spill{display:flex;align-items:center;gap:7px;background:rgba(0,255,128,.08);border:1px solid rgba(0,255,128,.25);border-radius:20px;padding:4px 12px;font-size:11px}
.sdot{width:8px;height:8px;border-radius:50%;background:var(--g);box-shadow:0 0 8px var(--g);animation:blink 1s infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.3}}
.htime{font-family:'Orbitron',sans-serif;font-size:13px;color:var(--c);text-shadow:0 0 10px var(--c)}
.nav{display:flex;background:rgba(0,10,20,.9);border-bottom:1px solid var(--bdr);padding:0 20px;gap:2px;overflow-x:auto}
.ntab{padding:10px 18px;font-size:10px;letter-spacing:1px;color:rgba(0,255,255,.45);cursor:pointer;border-bottom:2px solid transparent;transition:all .2s;white-space:nowrap;font-family:'Orbitron',sans-serif}
.ntab:hover{color:var(--c)}
.ntab.active{color:var(--c);border-bottom-color:var(--c);text-shadow:0 0 10px var(--c)}
.main{flex:1;padding:14px;display:flex;flex-direction:column;gap:14px}
.card{background:var(--card);border:1px solid var(--bdr);border-radius:8px;padding:14px;backdrop-filter:blur(10px);position:relative;overflow:hidden}
.card::before{content:'';position:absolute;top:0;left:0;right:0;height:1px;background:linear-gradient(90deg,transparent,var(--c),transparent);opacity:.4}
.ctitle{font-family:'Orbitron',sans-serif;font-size:10px;letter-spacing:2px;color:var(--c);margin-bottom:12px;display:flex;align-items:center;gap:8px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.g2{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.g21{display:grid;grid-template-columns:2fr 1fr;gap:12px}
@media(max-width:1100px){.g4{grid-template-columns:repeat(2,1fr)}.g21{grid-template-columns:1fr}}
@media(max-width:700px){.g4,.g3,.g2{grid-template-columns:1fr}}
.mc{background:linear-gradient(135deg,rgba(0,20,40,.9),rgba(0,40,60,.7));border:1px solid var(--bdr);border-radius:8px;padding:14px;position:relative;overflow:hidden;transition:all .3s;cursor:default}
.mc:hover{border-color:var(--c);box-shadow:0 0 18px rgba(0,255,255,.1);transform:translateY(-2px)}
.mc::after{content:'';position:absolute;bottom:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--c),transparent)}
.micon{font-size:22px;margin-bottom:6px}
.mval{font-family:'Orbitron',sans-serif;font-size:26px;font-weight:700;color:#fff;text-shadow:0 0 10px rgba(255,255,255,.3)}
.mlbl{font-size:9px;color:rgba(0,255,255,.6);letter-spacing:1px;margin-top:3px}
.msub{font-size:9px;color:rgba(255,255,255,.3);margin-top:2px}
.mbar{height:3px;background:rgba(255,255,255,.08);border-radius:2px;margin-top:8px;overflow:hidden}
.mbfill{height:100%;border-radius:2px;transition:width .5s ease}
.tab-content{display:none}
.tab-content.active{display:flex;flex-direction:column;gap:14px}
#globe-canvas{width:100%;height:370px;display:block}
.threat-item{display:flex;align-items:flex-start;gap:10px;padding:9px;background:rgba(0,0,0,.3);border-radius:6px;border-left:3px solid var(--r);margin-bottom:7px;animation:slin .3s ease}
@keyframes slin{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:translateX(0)}}
.threat-item.HIGH{border-left-color:var(--o)}
.threat-item.MEDIUM{border-left-color:var(--y)}
.threat-item.LOW{border-left-color:var(--g)}
.threat-item.INFO{border-left-color:var(--c)}
.tbadge{font-size:8px;padding:2px 6px;border-radius:3px;font-weight:bold;white-space:nowrap}
.bCRITICAL{background:rgba(255,0,64,.2);color:var(--r);border:1px solid var(--r)}
.bHIGH{background:rgba(255,102,0,.2);color:var(--o);border:1px solid var(--o)}
.bMEDIUM{background:rgba(255,204,0,.2);color:var(--y);border:1px solid var(--y)}
.bLOW{background:rgba(0,255,128,.2);color:var(--g);border:1px solid var(--g)}
.bINFO{background:rgba(0,255,255,.2);color:var(--c);border:1px solid var(--c)}
.phase-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
@media(max-width:900px){.phase-grid{grid-template-columns:repeat(4,1fr)}}
@media(max-width:600px){.phase-grid{grid-template-columns:repeat(2,1fr)}}
.pi{background:rgba(0,255,128,.05);border:1px solid rgba(0,255,128,.2);border-radius:6px;padding:10px 6px;text-align:center;transition:all .3s;cursor:pointer}
.pi:hover{background:rgba(0,255,128,.1);border-color:var(--g);transform:scale(1.05)}
.pi.off{background:rgba(255,0,64,.04);border-color:rgba(255,0,64,.18)}
.pnum{font-family:'Orbitron',sans-serif;font-size:15px;font-weight:700;color:var(--g)}
.pi.off .pnum{color:rgba(255,0,64,.55)}
.pname{font-size:7px;color:rgba(255,255,255,.45);margin-top:3px;letter-spacing:.5px}
.pst{font-size:8px;margin-top:3px}
.elog{height:200px;overflow-y:auto;font-size:11px;line-height:1.9}
.elog::-webkit-scrollbar{width:4px}
.elog::-webkit-scrollbar-thumb{background:var(--cd);border-radius:2px}
.lentry{display:flex;gap:8px;padding:2px 0;border-bottom:1px solid rgba(255,255,255,.03)}
.ltime{color:rgba(0,255,255,.4);white-space:nowrap}
.lINFO{color:var(--c)}.lWARN{color:var(--y)}.lERR{color:var(--r)}.lOK{color:var(--g)}
.lmsg{color:rgba(255,255,255,.65)}
.mitre-wrap{overflow-x:auto}
.mitre-grid{display:grid;grid-template-columns:repeat(11,1fr);gap:4px;font-size:8px;min-width:900px}
.mtactic{background:rgba(0,80,180,.18);border:1px solid rgba(0,100,200,.35);border-radius:4px;padding:6px 4px}
.mtname{font-size:7px;color:rgba(100,180,255,.8);text-align:center;margin-bottom:4px;font-weight:bold;letter-spacing:.5px}
.mtech{background:rgba(0,50,100,.4);border-radius:2px;padding:2px 3px;margin-bottom:2px;font-size:7px;color:rgba(255,255,255,.45);cursor:pointer;transition:all .2s}
.mtech:hover{background:rgba(0,100,200,.4);color:#fff}
.mtech.det{background:rgba(255,0,64,.28);color:var(--r);border:1px solid rgba(255,0,64,.4)}
.chat-box{display:flex;flex-direction:column;height:340px}
.chat-msgs{flex:1;overflow-y:auto;padding:8px;display:flex;flex-direction:column;gap:8px}
.chat-msgs::-webkit-scrollbar{width:4px}
.chat-msgs::-webkit-scrollbar-thumb{background:var(--cd)}
.cmsg{max-width:85%;padding:8px 12px;border-radius:8px;font-size:12px;line-height:1.5;animation:fin .3s ease}
@keyframes fin{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
.cmsg.user{align-self:flex-end;background:rgba(0,100,200,.3);border:1px solid rgba(0,100,200,.4);color:#fff}
.cmsg.ai{align-self:flex-start;background:rgba(0,255,255,.05);border:1px solid rgba(0,255,255,.2);color:var(--text)}
.ailbl{font-size:9px;color:var(--c);margin-bottom:4px;font-family:'Orbitron',sans-serif}
.cinput-row{display:flex;gap:8px;padding:8px;border-top:1px solid var(--bdr)}
.cinput{flex:1;background:rgba(0,0,0,.5);border:1px solid var(--bdr);border-radius:6px;padding:8px 12px;color:#fff;font-family:'Share Tech Mono',monospace;font-size:12px;outline:none;transition:border-color .2s}
.cinput:focus{border-color:var(--c)}
.csend{background:rgba(0,255,255,.1);border:1px solid var(--cd);color:var(--c);padding:8px 16px;border-radius:6px;cursor:pointer;font-family:'Orbitron',sans-serif;font-size:10px;transition:all .2s}
.csend:hover{background:rgba(0,255,255,.2);box-shadow:0 0 10px var(--cd)}
.abtn{padding:9px 18px;border-radius:6px;font-family:'Orbitron',sans-serif;font-size:10px;letter-spacing:1px;cursor:pointer;transition:all .2s;border:1px solid}
.bred{background:rgba(255,0,64,.12);border-color:var(--r);color:var(--r)}
.bred:hover{background:rgba(255,0,64,.28);box-shadow:0 0 14px rgba(255,0,64,.3)}
.bgrn{background:rgba(0,255,128,.08);border-color:var(--g);color:var(--g)}
.bgrn:hover{background:rgba(0,255,128,.2);box-shadow:0 0 14px rgba(0,255,128,.3)}
.byel{background:rgba(255,204,0,.08);border-color:var(--y);color:var(--y)}
.byel:hover{background:rgba(255,204,0,.2);box-shadow:0 0 14px rgba(255,204,0,.3)}
.bcyn{background:rgba(0,255,255,.08);border-color:var(--c);color:var(--c)}
.bcyn:hover{background:rgba(0,255,255,.2);box-shadow:0 0 14px rgba(0,255,255,.3)}
.typing{display:flex;gap:4px;padding:8px 12px;align-self:flex-start}
.tdot{width:6px;height:6px;border-radius:50%;background:var(--c);animation:typ 1.2s infinite}
.tdot:nth-child(2){animation-delay:.2s}.tdot:nth-child(3){animation-delay:.4s}
@keyframes typ{0%,60%,100%{transform:translateY(0);opacity:.4}30%{transform:translateY(-6px);opacity:1}}
::-webkit-scrollbar{width:6px;height:6px}
::-webkit-scrollbar-track{background:rgba(0,0,0,.3)}
::-webkit-scrollbar-thumb{background:var(--cd);border-radius:3px}
.intel-item{padding:10px;background:rgba(0,0,0,.3);border-radius:6px;border-left:3px solid var(--purple);margin-bottom:8px}
.intel-title{font-size:12px;color:#fff;margin-bottom:4px}
.intel-meta{font-size:10px;color:rgba(255,255,255,.4)}
.net-node{position:absolute;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;cursor:pointer;transition:all .3s}
#topology{position:relative;height:280px;overflow:hidden;background:rgba(0,0,0,.2);border-radius:6px}
</style>
</head>
<body>
<div class="app">

<!-- HEADER -->
<header class="header">
  <div class="logo">
    <div class="logo-icon">&#x1F6E1;&#xFE0F;</div>
    <div>
      <h1>AETHER-X</h1>
      <p>AUTONOMOUS EVOLVED THREAT HOLISTIC EVALUATION &amp; RESPONSE EXTREME</p>
    </div>
  </div>
  <div class="hstatus">
    <div class="spill"><div class="sdot"></div><span id="sys-mode">ACTIVE</span></div>
