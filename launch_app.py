#!/usr/bin/env python3
"""
AETHER-X KERNEL APP LAUNCHER
Quick launcher for the web application
"""

import webbrowser
import time
import threading
import subprocess
import sys

def launch_browser():
    """Launch web browser after a short delay"""
    time.sleep(3)  # Wait for server to start
    webbrowser.open('http://localhost:5000')
    print("🌐 Browser opened to: http://localhost:5000")

def main():
    print("🚀 AETHER-X KERNEL APP LAUNCHER")
    print("=" * 50)
    print("📱 Starting web server...")
    print("🌐 Opening browser in 3 seconds...")
    print("=" * 50)
    
    # Start browser in background
    browser_thread = threading.Thread(target=launch_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start the web server
    try:
        subprocess.run([sys.executable, 'real_system_monitor.py'])
    except KeyboardInterrupt:
        print("\n🛑 AETHER-X KERNEL stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
