#!/usr/bin/env python3
"""
AETHER-X - Autonomous Evolved Threat Holistic Evaluation & Response eXtreme
"Ultimate Earth-Grade" AI Security System

Main Entry Point
"""

import os
import sys
import asyncio
import signal

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from aether_core.core_singularity import AetherCore


def print_banner():
    """Print AETHER-X banner"""
    print("""
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     ██████╗ ███████╗████████╗██████╗  ██████╗     ██████╗ ██████╗  ║
    ║     ██╔══██╗██╔════╝╚══██╔══╝██╔══██╗██╔═══██╗    ██╔══██╗██╔══██╗ ║
    ║     ██████╔╝█████╗     ██║   ██████╔╝██║   ██║    ██████╔╝██████╔╝ ║
    ║     ██╔══██╗██╔══╝     ██║   ██╔══██╗██║   ██║    ██╔══██╗██╔══██╗ ║
    ║     ██║  ██║███████╗   ██║   ██║  ██║╚██████╔╝    ██████╔╝██║  ██║ ║
    ║     ╚═╝  ╚═╝╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝     ╚═════╝ ╚═╝  ╚═╝ ║
    ║                                                                   ║
    ║        Autonomous Evolved Threat Holistic Evaluation & Response       ║
    ║                     "Ultimate Earth-Grade" AI Security              ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """)


async def main():
    """Main entry point"""
    print_banner()
    print("🚀 Initializing AETHER-X Core Singularity...\n")
    
    # Create core
    core = AetherCore()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        print("\n\n🛑 Shutting down AETHER-X...")
        asyncio.create_task(core.stop())
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start AETHER-X
    await core.start()
    
    print("\n" + "="*70)
    print("✅ AETHER-X IS NOW ACTIVE")
    print("="*70)
    print(f"""
    🧠 Core: {core.config.core.name} v{core.config.core.version}
    ⚡ Mode: {core.mode.value.upper()}
    🎯 Normalcy Score: {core.normalcy_score}/100
    
    📊 War Room Dashboard: http://localhost:3000
    
    Press Ctrl+C to stop
    """)
    
    # Keep running
    try:
        while True:
            await asyncio.sleep(10)
            status = core.get_status()
            print(f"\r🛡️ AETHER-X | Score: {status['normalcy_score']:.1f} | Threats: {status['total_threats']} | CPU: {status['metrics']['cpu_percent']:.1f}% | Mode: {status['mode'].upper()}", end="")
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down AETHER-X...")
        await core.stop()
        print("✅ AETHER-X stopped safely")


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    asyncio.run(main())
