import platform
import subprocess
import logging
import shutil
from typing import Set

logger = logging.getLogger("AETHER-X.Firewall")


class FirewallManager:
    def __init__(self):
        sysname = platform.system().lower()
        self._is_windows = sysname.startswith("win")
        self._is_linux = sysname.startswith("linux")
        self._blocked: Set[str] = set()

    def block_ip(self, ip: str) -> bool:
        if ip in self._blocked:
            return True
        ok = False
        if self._is_windows:
            try:
                rule_name = f"AETHER_X_Block_{ip}"
                cmd = [
                    "netsh",
                    "advfirewall",
                    "firewall",
                    "add",
                    "rule",
                    f"name={rule_name}",
                    "dir=in",
                    "action=block",
                    f"remoteip={ip}",
                    "enable=yes",
                ]
                subprocess.run(cmd, check=False, capture_output=True)
                cmd_out = [
                    "netsh",
                    "advfirewall",
                    "firewall",
                    "add",
                    "rule",
                    f"name={rule_name}_out",
                    "dir=out",
                    "action=block",
                    f"remoteip={ip}",
                    "enable=yes",
                ]
                subprocess.run(cmd_out, check=False, capture_output=True)
                ok = True
            except Exception as e:
                logger.error(f"Firewall block failed for {ip}: {e}")
        elif self._is_linux:
            try:
                if shutil.which("nft"):
                    subprocess.run(["nft","add","rule","inet","filter","input","ip","saddr",ip,"drop"], check=False, capture_output=True)
                    subprocess.run(["nft","add","rule","inet","filter","output","ip","daddr",ip,"drop"], check=False, capture_output=True)
                    ok = True
                else:
                    subprocess.run(["iptables","-I","INPUT","-s",ip,"-j","DROP"], check=False, capture_output=True)
                    subprocess.run(["iptables","-I","OUTPUT","-d",ip,"-j","DROP"], check=False, capture_output=True)
                    ok = True
            except Exception as e:
                logger.error(f"Linux firewall block failed for {ip}: {e}")
        if ok or (not self._is_windows and not self._is_linux):
            self._blocked.add(ip)
            return True
        return False

    def unblock_ip(self, ip: str) -> bool:
        ok = False
        if self._is_windows:
            try:
                rule_name = f"AETHER_X_Block_{ip}"
                cmd = [
                    "netsh",
                    "advfirewall",
                    "firewall",
                    "delete",
                    "rule",
                    f"name={rule_name}",
                ]
                subprocess.run(cmd, check=False, capture_output=True)
                cmd_out = [
                    "netsh",
                    "advfirewall",
                    "firewall",
                    "delete",
                    "rule",
                    f"name={rule_name}_out",
                ]
                subprocess.run(cmd_out, check=False, capture_output=True)
                ok = True
            except Exception as e:
                logger.error(f"Firewall unblock failed for {ip}: {e}")
        elif self._is_linux:
            try:
                if shutil.which("nft"):
                    subprocess.run(["nft","delete","rule","inet","filter","input","ip","saddr",ip,"drop"], check=False, capture_output=True)
                    subprocess.run(["nft","delete","rule","inet","filter","output","ip","daddr",ip,"drop"], check=False, capture_output=True)
                    ok = True
                else:
                    subprocess.run(["iptables","-D","INPUT","-s",ip,"-j","DROP"], check=False, capture_output=True)
                    subprocess.run(["iptables","-D","OUTPUT","-d",ip,"-j","DROP"], check=False, capture_output=True)
                    ok = True
            except Exception as e:
                logger.error(f"Linux firewall unblock failed for {ip}: {e}")
        if ok or (not self._is_windows and not self._is_linux):
            if ip in self._blocked:
                self._blocked.remove(ip)
            return True
        return False

    def is_blocked(self, ip: str) -> bool:
        return ip in self._blocked

    def blocked_ips(self):
        return list(self._blocked)
