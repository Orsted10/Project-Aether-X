import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from datetime import datetime
from aether_core.config import AetherConfig
from aether_core.network.network_sentinel import NetworkSentinel
from aether_core.core_singularity import AetherCore
import threading, asyncio, os, json, csv

class DesktopWarRoom:
    def __init__(self, sentinel: NetworkSentinel):
        self.sentinel = sentinel
        self.root = tk.Tk()
        self.root.title("AETHER-X War Room")
        self.root.geometry("1200x800")
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except Exception:
            pass
        self._apply_style()
        self._build_ui()
        self._schedule_refresh()

    def _apply_style(self):
        self.style.configure("TFrame", background="#050a06")
        self.style.configure("TLabel", background="#0c140e", foreground="#00ff66", padding=6, font=("Consolas", 10))
        self.style.configure("Header.TLabel", background="#0c140e", foreground="#00c957", padding=4, font=("Consolas", 10, "bold"))
        self.style.configure("Metric.TLabel", background="#0c140e", foreground="#00ff66", font=("Consolas", 28, "bold"))
        self.style.configure("Card.TFrame", background="#0c140e", borderwidth=1, relief="solid")
        self.style.configure("TButton", background="#00c957", foreground="#021208")
        self.style.map("TButton", background=[("active", "#00ff66")], foreground=[("active", "#021208")])

    def _build_ui(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True)
        self.dashboard = ttk.Frame(nb)
        self.blocks = ttk.Frame(nb)
        self.policies = ttk.Frame(nb)
        self.lists = ttk.Frame(nb)
        self.settings = ttk.Frame(nb)
        self.simulate = ttk.Frame(nb)
        self.coretab = ttk.Frame(nb)
        self.logs = ttk.Frame(nb)
        nb.add(self.dashboard, text="Dashboard")
        nb.add(self.blocks, text="Blocks")
        nb.add(self.policies, text="Policies")
        nb.add(self.lists, text="Allow/Deny")
        nb.add(self.settings, text="Settings")
        nb.add(self.simulate, text="Simulate")
        nb.add(self.coretab, text="Core")
        nb.add(self.logs, text="Logs")
        self._build_dashboard()
        self._build_blocks()
        self._build_policies()
        self._build_lists()
        self._build_settings()
        self._build_simulate()
        self._build_core()
        self._build_logs()

    def _build_dashboard(self):
        outer = ttk.Frame(self.dashboard)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        top = ttk.Frame(outer)
        top.pack(fill="x")
        self._card_blocked = self._make_metric_card(top, "Blocked IPs")
        self._card_threats = self._make_metric_card(top, "Threats")
        self._card_policies = self._make_metric_card(top, "Policy Hits")
        self._card_reputation = self._make_metric_card(top, "Reputation Size")
        mid = ttk.Frame(outer)
        mid.pack(fill="both", expand=True, pady=(10, 0))
        left = ttk.Frame(mid, style="Card.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        head_left = ttk.Label(left, text="Recent Summaries", style="Header.TLabel")
        head_left.pack(fill="x")
        self.summary_tree = ttk.Treeview(left, columns=("time", "type", "sig", "src", "count"), show="headings", height=14)
        for col, w in [("time", 180), ("type", 160), ("sig", 420), ("src", 160), ("count", 80)]:
            self.summary_tree.heading(col, text=col.capitalize())
            self.summary_tree.column(col, width=w, anchor="w")
        self.summary_tree.pack(fill="both", expand=True, padx=8, pady=8)
        right = ttk.Frame(mid, style="Card.TFrame")
        right.pack(side="left", fill="both", expand=False)
        head_right = ttk.Label(right, text="Expiring Blocks", style="Header.TLabel")
        head_right.pack(fill="x")
        self.expiring_tree = ttk.Treeview(right, columns=("ip", "expires"), show="headings", height=14)
        for col, w in [("ip", 200), ("expires", 240)]:
            self.expiring_tree.heading(col, text=col.capitalize())
            self.expiring_tree.column(col, width=w, anchor="w")
        self.expiring_tree.pack(fill="both", expand=True, padx=8, pady=8)
        bottom = ttk.Frame(outer)
        bottom.pack(fill="x", pady=(10, 0))
        btn = ttk.Button(bottom, text="Refresh Now", command=self._refresh)
        btn.pack(side="right")

    def _build_blocks(self):
        outer = ttk.Frame(self.blocks)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        top = ttk.Frame(outer)
        top.pack(fill="x")
        ttk.Label(top, text="IP").pack(side="left")
        self.ip_entry = ttk.Entry(top, width=24)
        self.ip_entry.pack(side="left", padx=6)
        ttk.Label(top, text="TTL(s)").pack(side="left")
        self.ttl_entry = ttk.Entry(top, width=8)
        self.ttl_entry.pack(side="left", padx=6)
        ttk.Button(top, text="Block", command=self._block_ip).pack(side="left", padx=6)
        ttk.Button(top, text="Unblock", command=self._unblock_selected).pack(side="left", padx=6)
        ttk.Button(top, text="Unblock Selected", command=self._unblock_multi).pack(side="left", padx=6)
        ttk.Button(top, text="Abuse Report", command=self._abuse_report).pack(side="left", padx=6)
        ttk.Button(top, text="Refresh", command=self._refresh_blocks).pack(side="left", padx=6)
        self.blocked_tree = ttk.Treeview(outer, columns=("ip",), show="headings", height=22)
        self.blocked_tree.heading("ip", text="IP")
        self.blocked_tree.column("ip", width=300, anchor="w")
        self.blocked_tree.pack(fill="both", expand=True, pady=(8, 0))

    def _build_policies(self):
        outer = ttk.Frame(self.policies)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        self.pol_tree = ttk.Treeview(outer, columns=("pattern","regex","threshold","action","min_sev","ttl","rl","rw","block_dest"), show="headings", height=16)
        for col, header, w in [
            ("pattern","pattern",260),
            ("regex","regex",60),
            ("threshold","threshold",80),
            ("action","action",100),
            ("min_sev","min_severity",100),
            ("ttl","block_ttl_seconds",120),
            ("rl","rate_limit",90),
            ("rw","rate_window",90),
            ("block_dest","block_dest",90),
        ]:
            self.pol_tree.heading(col, text=header)
            self.pol_tree.column(col, width=w, anchor="w")
        self.pol_tree.bind("<<TreeviewSelect>>", self._on_policy_select)
        self.pol_tree.pack(fill="both", expand=True)
        form = ttk.Frame(outer)
        form.pack(fill="x", pady=8)
        self.var_pat = tk.StringVar()
        self.var_regex = tk.BooleanVar()
        self.var_thr = tk.StringVar()
        self.var_act = tk.StringVar()
        self.var_min = tk.StringVar()
        self.var_ttl = tk.StringVar()
        self.var_rl = tk.StringVar()
        self.var_rw = tk.StringVar()
        self.var_bd = tk.BooleanVar()
        ttk.Label(form, text="Pattern").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_pat, width=40).grid(row=0, column=1, padx=6, pady=2, sticky="w")
        ttk.Checkbutton(form, text="Regex", variable=self.var_regex).grid(row=0, column=2, padx=6)
        ttk.Label(form, text="Threshold").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_thr, width=12).grid(row=1, column=1, padx=6, pady=2, sticky="w")
        ttk.Label(form, text="Action").grid(row=1, column=2, sticky="e")
        self.act_combo = ttk.Combobox(form, values=["", "raise_severity", "block_dest", "tag_only"], textvariable=self.var_act, width=18, state="readonly")
        self.act_combo.grid(row=1, column=3, padx=6, pady=2, sticky="w")
        ttk.Label(form, text="Min Sev").grid(row=2, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_min, width=12).grid(row=2, column=1, padx=6, pady=2, sticky="w")
        ttk.Label(form, text="TTL").grid(row=2, column=2, sticky="e")
        ttk.Entry(form, textvariable=self.var_ttl, width=12).grid(row=2, column=3, padx=6, pady=2, sticky="w")
        ttk.Label(form, text="Rate Limit").grid(row=3, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_rl, width=12).grid(row=3, column=1, padx=6, pady=2, sticky="w")
        ttk.Label(form, text="Rate Window").grid(row=3, column=2, sticky="e")
        ttk.Entry(form, textvariable=self.var_rw, width=12).grid(row=3, column=3, padx=6, pady=2, sticky="w")
        ttk.Checkbutton(form, text="Block Dest", variable=self.var_bd).grid(row=4, column=1, padx=6, pady=4, sticky="w")
        btns = ttk.Frame(outer)
        btns.pack(fill="x")
        ttk.Button(btns, text="Add", command=self._add_policy).pack(side="left", padx=4)
        ttk.Button(btns, text="Update", command=self._update_policy).pack(side="left", padx=4)
        ttk.Button(btns, text="Remove", command=self._remove_policy).pack(side="left", padx=4)
        ttk.Button(btns, text="Export CSV", command=self._export_policies_csv).pack(side="left", padx=4)
        ttk.Button(btns, text="Import CSV", command=self._import_policies_csv).pack(side="left", padx=4)
        ttk.Button(btns, text="Refresh", command=self._refresh_policies).pack(side="left", padx=4)
        tpl = ttk.Frame(outer)
        tpl.pack(fill="x", pady=8)
        ttk.Label(tpl, text="Templates").pack(side="left", padx=6)
        ttk.Button(tpl, text="Exfiltration", command=lambda:self._apply_template("exfil")).pack(side="left", padx=4)
        ttk.Button(tpl, text="Recon", command=lambda:self._apply_template("recon")).pack(side="left", padx=4)
        ttk.Button(tpl, text="DoS", command=lambda:self._apply_template("dos")).pack(side="left", padx=4)

    def _build_lists(self):
        outer = ttk.Frame(self.lists)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        left = ttk.Frame(outer)
        left.pack(side="left", fill="both", expand=True, padx=(0,10))
        ttk.Label(left, text="Allowlist").pack(anchor="w")
        self.allow_list = tk.Listbox(left, height=16)
        self.allow_list.pack(fill="both", expand=True)
        lctrl = ttk.Frame(left)
        lctrl.pack(fill="x", pady=6)
        self.allow_entry = ttk.Entry(lctrl, width=28)
        self.allow_entry.pack(side="left", padx=4)
        ttk.Button(lctrl, text="Add", command=lambda:self._add_cidr(True)).pack(side="left", padx=4)
        ttk.Button(lctrl, text="Remove", command=lambda:self._remove_cidr(True)).pack(side="left", padx=4)
        right = ttk.Frame(outer)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="Denylist").pack(anchor="w")
        self.deny_list = tk.Listbox(right, height=16)
        self.deny_list.pack(fill="both", expand=True)
        rctrl = ttk.Frame(right)
        rctrl.pack(fill="x", pady=6)
        self.deny_entry = ttk.Entry(rctrl, width=28)
        self.deny_entry.pack(side="left", padx=4)
        ttk.Button(rctrl, text="Add", command=lambda:self._add_cidr(False)).pack(side="left", padx=4)
        ttk.Button(rctrl, text="Remove", command=lambda:self._remove_cidr(False)).pack(side="left", padx=4)
        lbtns = ttk.Frame(outer)
        lbtns.pack(fill="x", pady=6)
        ttk.Button(lbtns, text="Export CSV", command=self._export_lists_csv).pack(side="left", padx=4)
        ttk.Button(lbtns, text="Import CSV", command=self._import_lists_csv).pack(side="left", padx=4)
        ttk.Button(lbtns, text="Refresh", command=self._refresh_lists).pack(side="left", padx=4)

    def _build_settings(self):
        outer = ttk.Frame(self.settings)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        self.set_thr = tk.StringVar(value=str(getattr(self.sentinel.config.phase2,"alert_severity_threshold",2)))
        self.set_ttl = tk.StringVar(value=str(getattr(self.sentinel.config.phase2,"block_ttl_seconds",0)))
        self.set_ded = tk.StringVar(value=str(getattr(self.sentinel.config.phase2,"alert_dedupe_window_seconds",0)))
        self.set_win = tk.StringVar(value=str(getattr(self.sentinel.config.phase2,"alert_summary_window_seconds",0)))
        self.set_bd = tk.BooleanVar(value=bool(getattr(self.sentinel.config.phase2,"block_dest_on_alert",False)))
        self.set_rpb = tk.BooleanVar(value=bool(getattr(self.sentinel.config.phase2,"redis_persist_blocks",False)))
        self.set_rps = tk.BooleanVar(value=bool(getattr(self.sentinel.config.phase2,"redis_persist_summaries",False)))
        grid = ttk.Frame(outer)
        grid.pack(fill="x")
        ttk.Label(grid, text="Alert Threshold").grid(row=0,column=0,sticky="e")
        ttk.Entry(grid, textvariable=self.set_thr, width=10).grid(row=0,column=1,sticky="w",padx=6,pady=4)
        ttk.Label(grid, text="Block TTL (s)").grid(row=1,column=0,sticky="e")
        ttk.Entry(grid, textvariable=self.set_ttl, width=10).grid(row=1,column=1,sticky="w",padx=6,pady=4)
        ttk.Label(grid, text="Dedupe Window (s)").grid(row=2,column=0,sticky="e")
        ttk.Entry(grid, textvariable=self.set_ded, width=10).grid(row=2,column=1,sticky="w",padx=6,pady=4)
        ttk.Label(grid, text="Summary Window (s)").grid(row=3,column=0,sticky="e")
        ttk.Entry(grid, textvariable=self.set_win, width=10).grid(row=3,column=1,sticky="w",padx=6,pady=4)
        ttk.Checkbutton(grid, text="Block Dest On Alert", variable=self.set_bd).grid(row=0,column=2, padx=12, sticky="w")
        ttk.Checkbutton(grid, text="Redis Persist Blocks", variable=self.set_rpb).grid(row=1,column=2, padx=12, sticky="w")
        ttk.Checkbutton(grid, text="Redis Persist Summaries", variable=self.set_rps).grid(row=2,column=2, padx=12, sticky="w")
        btns = ttk.Frame(outer)
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="Apply", command=self._apply_settings).pack(side="left", padx=4)
        try:
            import toml
            ttk.Button(btns, text="Save Runtime Config", command=self._save_runtime).pack(side="left", padx=4)
            ttk.Button(btns, text="Load Runtime Config", command=self._load_runtime).pack(side="left", padx=4)
            ttk.Button(btns, text="Export Bundle", command=self._export_bundle).pack(side="left", padx=4)
        except Exception:
            pass

    def _build_simulate(self):
        outer = ttk.Frame(self.simulate)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        self.sim_text = ScrolledText(outer, height=16)
        self.sim_text.pack(fill="both", expand=True)
        btns = ttk.Frame(outer)
        btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="Process JSON", command=self._process_json).pack(side="left", padx=4)
        ttk.Button(btns, text="Sample Alert", command=self._sample_alert).pack(side="left", padx=4)
        ttk.Button(btns, text="Duplicate x10", command=lambda:self._duplicate(10)).pack(side="left", padx=4)
        ttk.Button(btns, text="Duplicate x100", command=lambda:self._duplicate(100)).pack(side="left", padx=4)

    def _build_core(self):
        outer = ttk.Frame(self.coretab)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        ctrls = ttk.Frame(outer)
        ctrls.pack(fill="x")
        ttk.Button(ctrls, text="Start Core", command=self._start_core).pack(side="left", padx=4)
        ttk.Button(ctrls, text="Stop Core", command=self._stop_core).pack(side="left", padx=4)
        ttk.Button(ctrls, text="Export Snapshot", command=self._export_snapshot).pack(side="left", padx=4)
        self.core_status = ttk.Label(outer, text="Core: stopped", style="Header.TLabel")
        self.core_status.pack(fill="x", pady=8)
        self.core_text = ScrolledText(outer, height=20, bg="#000000", fg="#00ff66", insertbackground="#00ff66", font=("Consolas", 10))
        self.core_text.pack(fill="both", expand=True)
        self._core = None
        self._core_thread = None

    def _build_logs(self):
        outer = ttk.Frame(self.logs)
        outer.pack(fill="both", expand=True, padx=10, pady=10)
        top = ttk.Frame(outer)
        top.pack(fill="x")
        ttk.Button(top, text="Refresh Logs", command=self._refresh_logs).pack(side="left")
        self.logs_text = ScrolledText(outer, height=28, bg="#000000", fg="#00ff66", insertbackground="#00ff66", font=("Consolas", 10))
        self.logs_text.pack(fill="both", expand=True)

    def _make_metric_card(self, parent, title):
        frame = ttk.Frame(parent, style="Card.TFrame")
        frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        lbl = ttk.Label(frame, text=title, style="Header.TLabel")
        lbl.pack(fill="x")
        val = ttk.Label(frame, text="0", style="Metric.TLabel")
        val.pack(anchor="w", padx=8, pady=8)
        return val

    def _schedule_refresh(self):
        self._refresh()
        self.root.after(5000, self._schedule_refresh)

    def _refresh(self):
        try:
            stats = self.sentinel.get_stats()
        except Exception:
            stats = {}
        blocked_count = 0
        try:
            ips = self.sentinel.get_blocked_ips()
            blocked_count = len(ips)
        except Exception:
            pass
        threats_count = stats.get("threats", 0)
        reputation_size = stats.get("reputation_size", 0)
        policy_hits = 0
        try:
            p = self.sentinel.get_policy_stats()
            if isinstance(p, dict) and "hits" in p:
                policy_hits = sum(p["hits"].values())
        except Exception:
            pass
        self._card_blocked.config(text=str(blocked_count))
        self._card_threats.config(text=str(threats_count))
        self._card_policies.config(text=str(policy_hits))
        self._card_reputation.config(text=str(reputation_size))
        try:
            summaries = self.sentinel.get_recent_summaries(20)
        except Exception:
            summaries = []
        for i in self.summary_tree.get_children():
            self.summary_tree.delete(i)
        for e in summaries:
            ts = e.get("timestamp", "")
            t = e.get("reason", "")
            sig = e.get("signature", "")
            src = e.get("source", "")
            cnt = e.get("count", "")
            try:
                if ts:
                    ts = datetime.fromisoformat(ts.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                pass
            self.summary_tree.insert("", "end", values=(ts, t, sig, src, cnt))
        try:
            expiring = self.sentinel.get_expiring_blocks(50)
        except Exception:
            expiring = []
        for i in self.expiring_tree.get_children():
            self.expiring_tree.delete(i)
        for it in expiring:
            self.expiring_tree.insert("", "end", values=(it.get("ip", ""), it.get("expires_at", "")))

    def _refresh_logs(self):
        try:
            base = os.path.join(os.getcwd(), "logs", "security_events.jsonl")
            if os.path.exists(base):
                with open(base, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()[-200:]
                    self.logs_text.delete("1.0", tk.END)
                    self.logs_text.insert(tk.END, "".join(lines))
        except Exception:
            pass

    def _start_core(self):
        if getattr(self, "_core", None) and getattr(self._core, "is_running", False):
            return
        self._core = AetherCore()
        def run():
            asyncio.run(self._core.start())
        self._core_thread = threading.Thread(target=run, daemon=True)
        self._core_thread.start()
        self.core_status.config(text="Core: starting")
        self.root.after(1500, self._update_core_status)

    def _stop_core(self):
        if not getattr(self, "_core", None) or not getattr(self._core, "is_running", False):
            return
        def run():
            asyncio.run(self._core.stop())
        threading.Thread(target=run, daemon=True).start()
        self.core_status.config(text="Core: stopping")
        self.root.after(1500, self._update_core_status)

    def _update_core_status(self):
        if not getattr(self, "_core", None):
            self.core_status.config(text="Core: stopped")
            return
        txt = []
        try:
            st = self._core.get_status()
            txt.append(f"mode: {st.get('mode')}")
            txt.append(f"normalcy: {st.get('metrics',{}).get('normalcy_score')}")
            txt.append(f"threats: {st.get('total_threats')}")
            subs = st.get("subsystems", {})
            txt.append(f"subsystems: {', '.join([k for k,v in subs.items() if v.get('active')])}")
            self.core_status.config(text="Core: running" if self._core.is_running else "Core: stopped")
        except Exception:
            self.core_status.config(text="Core: status unavailable")
        self.core_text.delete("1.0", tk.END)
        self.core_text.insert(tk.END, "\n".join(txt))
        if self._core and self._core.is_running:
            self.root.after(2000, self._update_core_status)

    def _export_snapshot(self):
        snap = {}
        try:
            snap["sentinel_stats"] = self.sentinel.get_stats()
        except Exception:
            snap["sentinel_stats"] = {}
        try:
            if getattr(self, "_core", None):
                snap["core_status"] = self._core.get_status()
        except Exception:
            snap["core_status"] = {}
        try:
            with open("warroom_export.json","w",encoding="utf-8") as f:
                json.dump(snap,f,indent=2)
            messagebox.showinfo("Exported","warroom_export.json written")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _refresh_blocks(self):
        try:
            ips = self.sentinel.get_blocked_ips()
        except Exception:
            ips = []
        for i in self.blocked_tree.get_children():
            self.blocked_tree.delete(i)
        for ip in ips:
            self.blocked_tree.insert("", "end", values=(ip,))

    def _block_ip(self):
        ip = self.ip_entry.get().strip()
        ttl = self.ttl_entry.get().strip()
        if not ip:
            return
        try:
            ttlv = int(ttl) if ttl else None
        except Exception:
            ttlv = None
        try:
            self.sentinel.block_ip(ip, ttl_override=ttlv)
            self._refresh_blocks()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _unblock_selected(self):
        sel = self.blocked_tree.selection()
        if not sel:
            ip = self.ip_entry.get().strip()
            if not ip:
                return
        else:
            ip = self.blocked_tree.item(sel[0])["values"][0]
        try:
            self.sentinel.unblock_ip(ip)
            self._refresh_blocks()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _unblock_multi(self):
        sels = self.blocked_tree.selection()
        if not sels:
            return
        for s in sels:
            ip = self.blocked_tree.item(s)["values"][0]
            try:
                self.sentinel.unblock_ip(ip)
            except Exception:
                pass
        self._refresh_blocks()

    def _abuse_report(self):
        sels = self.blocked_tree.selection()
        if not sels:
            messagebox.showinfo("Info", "Select IPs to report")
            return
        items = []
        for s in sels:
            ip = self.blocked_tree.item(s)["values"][0]
            items.append({"ip": ip, "timestamp": datetime.now().isoformat(), "reason": "policy_violation"})
        os.makedirs("reports", exist_ok=True)
        path = os.path.join("reports", f"abuse_report_{int(time.time())}.json")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"items": items}, f, indent=2)
            messagebox.showinfo("Report", f"Wrote {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _refresh_policies(self):
        for i in self.pol_tree.get_children():
            self.pol_tree.delete(i)
        pols = list(getattr(self.sentinel.config.phase2,"signature_policies",[]) or [])
        for p in pols:
            self.pol_tree.insert("", "end", values=(
                p.get("pattern",""),
                str(bool(p.get("regex",False))),
                p.get("threshold",""),
                p.get("action",""),
                p.get("min_severity",""),
                p.get("block_ttl_seconds",""),
                p.get("rate_limit",""),
                p.get("rate_window",""),
                str(bool(p.get("block_dest",False))),
            ))

    def _on_policy_select(self, evt):
        sel = self.pol_tree.selection()
        if not sel:
            return
        vals = self.pol_tree.item(sel[0])["values"]
        self.var_pat.set(vals[0])
        self.var_regex.set(vals[1].lower() == "true")
        self.var_thr.set(str(vals[2]))
        self.var_act.set(vals[3])
        self.var_min.set(str(vals[4]))
        self.var_ttl.set(str(vals[5]))
        self.var_rl.set(str(vals[6]))
        self.var_rw.set(str(vals[7]))
        self.var_bd.set(vals[8].lower() == "true")

    def _add_policy(self):
        p = {
            "pattern": self.var_pat.get().strip(),
            "regex": bool(self.var_regex.get()),
        }
        if self.var_thr.get().strip():
            p["threshold"] = int(self.var_thr.get().strip())
        if self.var_act.get().strip():
            p["action"] = self.var_act.get().strip()
        if self.var_min.get().strip():
            p["min_severity"] = int(self.var_min.get().strip())
        if self.var_ttl.get().strip():
            p["block_ttl_seconds"] = int(self.var_ttl.get().strip())
        if self.var_rl.get().strip():
            p["rate_limit"] = int(self.var_rl.get().strip())
        if self.var_rw.get().strip():
            p["rate_window"] = int(self.var_rw.get().strip())
        if self.var_bd.get():
            p["block_dest"] = True
        lst = list(getattr(self.sentinel.config.phase2,"signature_policies",[]) or [])
        lst.append(p)
        self.sentinel.config.phase2.signature_policies = lst
        self._refresh_policies()

    def _update_policy(self):
        sel = self.pol_tree.selection()
        if not sel:
            return
        idx = self.pol_tree.index(sel[0])
        lst = list(getattr(self.sentinel.config.phase2,"signature_policies",[]) or [])
        if idx < 0 or idx >= len(lst):
            return
        p = {
            "pattern": self.var_pat.get().strip(),
            "regex": bool(self.var_regex.get()),
        }
        if self.var_thr.get().strip():
            p["threshold"] = int(self.var_thr.get().strip())
        if self.var_act.get().strip():
            p["action"] = self.var_act.get().strip()
        if self.var_min.get().strip():
            p["min_severity"] = int(self.var_min.get().strip())
        if self.var_ttl.get().strip():
            p["block_ttl_seconds"] = int(self.var_ttl.get().strip())
        if self.var_rl.get().strip():
            p["rate_limit"] = int(self.var_rl.get().strip())
        if self.var_rw.get().strip():
            p["rate_window"] = int(self.var_rw.get().strip())
        if self.var_bd.get():
            p["block_dest"] = True
        lst[idx] = p
        self.sentinel.config.phase2.signature_policies = lst
        self._refresh_policies()

    def _remove_policy(self):
        sel = self.pol_tree.selection()
        if not sel:
            return
        idx = self.pol_tree.index(sel[0])
        lst = list(getattr(self.sentinel.config.phase2,"signature_policies",[]) or [])
        if idx < 0 or idx >= len(lst):
            return
        del lst[idx]
        self.sentinel.config.phase2.signature_policies = lst
        self._refresh_policies()

    def _apply_template(self, which: str):
        base = []
        if which == "exfil":
            base = [
                {"pattern": "Data Exfiltration", "threshold": 3, "block_dest": True, "block_ttl_seconds": 3600},
                {"pattern": "FTP PUT", "regex": False, "threshold": 3, "block_dest": True},
                {"pattern": "HTTP POST Large", "regex": False, "threshold": 3}
            ]
        elif which == "recon":
            base = [
                {"pattern": "Nmap", "regex": True, "threshold": 2},
                {"pattern": "Masscan", "regex": True, "threshold": 2},
                {"pattern": "ET SCAN", "regex": False, "threshold": 2}
            ]
        elif which == "dos":
            base = [
                {"pattern": "SYN flood", "regex": True, "threshold": 3, "block_dest": True},
                {"pattern": "Slowloris", "regex": True, "threshold": 3}
            ]
        lst = list(getattr(self.sentinel.config.phase2,"signature_policies",[]) or [])
        lst.extend(base)
        self.sentinel.config.phase2.signature_policies = lst
        self._refresh_policies()

    def _export_policies_csv(self):
        try:
            os.makedirs("exports", exist_ok=True)
            path = os.path.join("exports","policies.csv")
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["pattern","regex","threshold","action","min_severity","block_ttl_seconds","rate_limit","rate_window","block_dest"])
                for p in getattr(self.sentinel.config.phase2,"signature_policies",[]) or []:
                    w.writerow([
                        p.get("pattern",""),
                        int(bool(p.get("regex",False))),
                        p.get("threshold",""),
                        p.get("action",""),
                        p.get("min_severity",""),
                        p.get("block_ttl_seconds",""),
                        p.get("rate_limit",""),
                        p.get("rate_window",""),
                        int(bool(p.get("block_dest",False)))
                    ])
            messagebox.showinfo("Exported", f"Wrote {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _import_policies_csv(self):
        try:
            path = os.path.join("exports","policies.csv")
            if not os.path.exists(path):
                messagebox.showinfo("Info", f"{path} not found")
                return
            lst = []
            with open(path, "r", encoding="utf-8") as f:
                r = csv.DictReader(f)
                for row in r:
                    p = {"pattern": row.get("pattern","")}
                    if row.get("regex"): p["regex"] = bool(int(row["regex"]))
                    if row.get("threshold"): p["threshold"] = int(row["threshold"])
                    if row.get("action"): p["action"] = row["action"]
                    if row.get("min_severity"): p["min_severity"] = int(row["min_severity"])
                    if row.get("block_ttl_seconds"): p["block_ttl_seconds"] = int(row["block_ttl_seconds"])
                    if row.get("rate_limit"): p["rate_limit"] = int(row["rate_limit"])
                    if row.get("rate_window"): p["rate_window"] = int(row["rate_window"])
                    if row.get("block_dest"): p["block_dest"] = bool(int(row["block_dest"]))
                    lst.append(p)
            self.sentinel.config.phase2.signature_policies = lst
            self._refresh_policies()
            messagebox.showinfo("Imported", f"Loaded {len(lst)} policies from {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _refresh_lists(self):
        self.allow_list.delete(0, tk.END)
        self.deny_list.delete(0, tk.END)
        for c in getattr(self.sentinel.config.phase2,"allowlist",[]) or []:
            self.allow_list.insert(tk.END, c)
        for c in getattr(self.sentinel.config.phase2,"denylist",[]) or []:
            self.deny_list.insert(tk.END, c)

    def _add_cidr(self, is_allow):
        entry = self.allow_entry if is_allow else self.deny_entry
        val = entry.get().strip()
        if not val:
            return
        if is_allow:
            lst = list(getattr(self.sentinel.config.phase2,"allowlist",[]) or [])
            lst.append(val)
            self.sentinel.config.phase2.allowlist = lst
        else:
            lst = list(getattr(self.sentinel.config.phase2,"denylist",[]) or [])
            lst.append(val)
            self.sentinel.config.phase2.denylist = lst
        self._refresh_lists()

    def _remove_cidr(self, is_allow):
        if is_allow:
            sel = self.allow_list.curselection()
            if not sel:
                return
            idx = sel[0]
            lst = list(getattr(self.sentinel.config.phase2,"allowlist",[]) or [])
            if idx < len(lst):
                del lst[idx]
                self.sentinel.config.phase2.allowlist = lst
        else:
            sel = self.deny_list.curselection()
            if not sel:
                return
            idx = sel[0]
            lst = list(getattr(self.sentinel.config.phase2,"denylist",[]) or [])
            if idx < len(lst):
                del lst[idx]
                self.sentinel.config.phase2.denylist = lst
        self._refresh_lists()

    def _export_lists_csv(self):
        try:
            os.makedirs("exports", exist_ok=True)
            path = os.path.join("exports","lists.csv")
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["type","cidr"])
                for c in getattr(self.sentinel.config.phase2,"allowlist",[]) or []:
                    w.writerow(["allow", c])
                for c in getattr(self.sentinel.config.phase2,"denylist",[]) or []:
                    w.writerow(["deny", c])
            messagebox.showinfo("Exported", f"Wrote {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _import_lists_csv(self):
        try:
            path = os.path.join("exports","lists.csv")
            if not os.path.exists(path):
                messagebox.showinfo("Info", f"{path} not found")
                return
            allow, deny = [], []
            with open(path, "r", encoding="utf-8") as f:
                r = csv.DictReader(f)
                for row in r:
                    t = (row.get("type","") or "").lower()
                    cidr = row.get("cidr","").strip()
                    if not cidr: continue
                    if t == "allow":
                        allow.append(cidr)
                    elif t == "deny":
                        deny.append(cidr)
            self.sentinel.config.phase2.allowlist = allow
            self.sentinel.config.phase2.denylist = deny
            self._refresh_lists()
            messagebox.showinfo("Imported", f"Loaded {len(allow)} allow and {len(deny)} deny entries")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _export_bundle(self):
        import zipfile, time
        os.makedirs("exports", exist_ok=True)
        bundle = os.path.join("exports", f"bundle_{int(time.time())}.zip")
        pols = getattr(self.sentinel.config.phase2,"signature_policies",[]) or []
        lists = {"allowlist": getattr(self.sentinel.config.phase2,"allowlist",[]) or [], "denylist": getattr(self.sentinel.config.phase2,"denylist",[]) or []}
        blocks = self.sentinel.get_blocked_ips()
        env = {
            "AETHER_GELF_HOST": os.getenv("AETHER_GELF_HOST",""),
            "AETHER_GELF_PORT": os.getenv("AETHER_GELF_PORT",""),
            "OTEL_EXPORTER_OTLP_ENDPOINT": os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT","")
        }
        try:
            with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr("policies.json", json.dumps(pols, indent=2))
                z.writestr("lists.json", json.dumps(lists, indent=2))
                z.writestr("blocks.json", json.dumps(blocks, indent=2))
                z.writestr("siem_env.json", json.dumps(env, indent=2))
            messagebox.showinfo("Exported", f"Wrote {bundle}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _apply_settings(self):
        try:
            self.sentinel.config.phase2.alert_severity_threshold = int(self.set_thr.get().strip() or "2")
            self.sentinel.config.phase2.block_ttl_seconds = int(self.set_ttl.get().strip() or "0")
            self.sentinel.config.phase2.alert_dedupe_window_seconds = int(self.set_ded.get().strip() or "0")
            self.sentinel.config.phase2.alert_summary_window_seconds = int(self.set_win.get().strip() or "0")
            self.sentinel.config.phase2.block_dest_on_alert = bool(self.set_bd.get())
            self.sentinel.config.phase2.redis_persist_blocks = bool(self.set_rpb.get())
            self.sentinel.config.phase2.redis_persist_summaries = bool(self.set_rps.get())
            messagebox.showinfo("Applied", "Settings applied")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _save_runtime(self):
        try:
            import toml
            data = {"phase2": {}}
            p = self.sentinel.config.phase2
            for k in [
                "alert_severity_threshold","block_ttl_seconds","alert_dedupe_window_seconds",
                "alert_summary_window_seconds","block_dest_on_alert","signature_policies",
                "allowlist","denylist","redis_persist_blocks","redis_persist_summaries"
            ]:
                data["phase2"][k] = getattr(p, k)
            with open("config.runtime.toml","w",encoding="utf-8") as f:
                toml.dump(data,f)
            messagebox.showinfo("Saved", "config.runtime.toml written")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _load_runtime(self):
        try:
            import toml
            data = toml.load("config.runtime.toml")
            p = data.get("phase2",{})
            for k,v in p.items():
                if hasattr(self.sentinel.config.phase2, k):
                    setattr(self.sentinel.config.phase2, k, v)
            self.set_thr.set(str(getattr(self.sentinel.config.phase2,"alert_severity_threshold",2)))
            self.set_ttl.set(str(getattr(self.sentinel.config.phase2,"block_ttl_seconds",0)))
            self.set_ded.set(str(getattr(self.sentinel.config.phase2,"alert_dedupe_window_seconds",0)))
            self.set_win.set(str(getattr(self.sentinel.config.phase2,"alert_summary_window_seconds",0)))
            self.set_bd.set(bool(getattr(self.sentinel.config.phase2,"block_dest_on_alert",False)))
            self.set_rpb.set(bool(getattr(self.sentinel.config.phase2,"redis_persist_blocks",False)))
            self.set_rps.set(bool(getattr(self.sentinel.config.phase2,"redis_persist_summaries",False)))
            self._refresh_policies()
            self._refresh_lists()
            messagebox.showinfo("Loaded", "Runtime config applied")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _process_json(self):
        txt = self.sim_text.get("1.0", tk.END).strip()
        if not txt:
            return
        try:
            self.sentinel._process_eve_line(txt)
            messagebox.showinfo("OK", "Processed")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _sample_alert(self):
        sample = '{"event_type":"alert","src_ip":"198.51.100.10","dest_ip":"203.0.113.7","alert":{"severity":3,"signature":"Sample Signature"}}'
        self.sim_text.delete("1.0", tk.END)
        self.sim_text.insert(tk.END, sample)

    def _duplicate(self, n):
        txt = self.sim_text.get("1.0", tk.END).strip()
        if not txt:
            return
        try:
            for _ in range(n):
                self.sentinel._process_eve_line(txt)
            messagebox.showinfo("OK", "Injected")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def run(self):
        self._refresh_policies()
        self._refresh_lists()
        self._refresh_blocks()
        self._refresh_logs()
        try:
            self.root.bind("<Control-r>", lambda e: self._refresh())
            self.root.bind("<Control-b>", lambda e: self._block_ip())
        except Exception:
            pass
        self.root.mainloop()

def run_desktop():
    cfg = AetherConfig()
    ns = NetworkSentinel(cfg)
    app = DesktopWarRoom(ns)
    app.run()

if __name__ == "__main__":
    run_desktop()
