"""Find asyncio.time and other bugs in all Python files"""
import os

issues = []

for root, dirs, files in os.walk('aether_core'):
    for fname in files:
        if not fname.endswith('.py'):
            continue
        fpath = os.path.join(root, fname)
        try:
            with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            for i, line in enumerate(lines, 1):
                if 'asyncio.time' in line:
                    issues.append(f"asyncio.time: {fpath}:{i}: {line.strip()}")
                if 'asyncio.get_event_loop()' in line:
                    issues.append(f"deprecated get_event_loop: {fpath}:{i}: {line.strip()}")
        except Exception as e:
            issues.append(f"ERROR reading {fpath}: {e}")

if issues:
    print("ISSUES FOUND:")
    for issue in issues:
        print(f"  {issue}")
else:
    print("No asyncio.time issues found!")

# Also do a full import test of all modules
print("\n--- Import Test ---")
import sys
sys.path.insert(0, '.')

modules_to_test = [
    'aether_core.config',
    'aether_core.core_singularity',
    'aether_core.telemetry.system_monitor',
    'aether_core.network.network_sentinel',
    'aether_core.security.host_guardian',
    'aether_core.security.application_shield',
    'aether_core.security.mirror_realm',
    'aether_core.security.phantom_grid',
    'aether_core.security.data_vault',
    'aether_core.security.forensics',
    'aether_core.security.vuln_scanner',
    'aether_core.security.threat_platform',
    'aether_core.security.endpoint_guardian',
    'aether_core.security.email_security',
    'aether_core.security.cloud_security',
    'aether_core.security.ghost_protocol',
    'aether_core.security.ghost_kernel',
    'aether_core.security.quantum_wall',
    'aether_core.ai.adaptive_immune',
    'aether_core.ai.prophecy_engine',
    'aether_core.ai.singularity_ascension',
    'aether_core.ai.neural_hardening',
    'aether_core.agents.obsidian_agent',
    'aether_core.agents.vanguard_off',
    'aether_core.identity.identity_engine',
    'aether_core.governance.ethics_engine',
    'aether_core.intel.threat_intel',
    'aether_core.soc.security_ops_center',
    'aether_core.mesh.aether_mesh',
    'aether_core.api.rest_api',
    'aether_core.warroom.war_room_server',
]

passed = 0
failed = 0
for mod in modules_to_test:
    try:
        __import__(mod)
        print(f"  ✅ {mod}")
        passed += 1
    except Exception as e:
        print(f"  ❌ {mod}: {e}")
        failed += 1

print(f"\nImport Results: {passed} passed, {failed} failed")
