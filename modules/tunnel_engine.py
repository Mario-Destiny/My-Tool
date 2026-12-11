# modules/tunnel_engine.py
import os
import subprocess
import shutil
from modules.logger import log_to_report

def run_tunnel_engine(local_port=80):
    """
    Non-Expiring Cloudflare Tunnel Engine Interface.
    Automates the initialization of a persistent local-to-cloud bridge
    allowing static cloned workspace directories to be served securely online.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         ☁️  CLOUDFLARE TUNNEL ENGINE    │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print(f"  Target Local Mapping: \033[93mhttp://localhost:{local_port}\033[0m\n")

    # 1. Verification Phase: Confirm host environment layout supports execution
    print("\033[94m[*] Stage 1: Verifying native environment configurations...\033[0m")
    if not shutil.which("cloudflared"):
        print("\n  \033[91m[-] Missing Dependency: 'cloudflared' core engine binary not found.\033[0m")
        print("  └── Fix: Run 'sudo apt install cloudflared' or install manually via cloudflare packages.")
        return

    print("  \033[92m[+] Found 'cloudflared' binary dependency smoothly.\033[0m")
    print("\033[94m[*] Stage 2: Spawning persistent tunnel connection pipeline...\033[0m")
    print("  [!] Running background tunnel. Use Ctrl+C inside the terminal to kill this workspace process.")
    
    # 2. Execution Phase: Bind native local port to Cloudflare CDN distribution nodes
    tunnel_cmd = [
        "cloudflared", 
        "tunnel", 
        "--url", f"http://localhost:{local_port}"
    ]

    try:
        # Run process directly in foreground so the operator can view tracking logs in real-time
        process = subprocess.run(tunnel_cmd, check=True)
        
    except KeyboardInterrupt:
        print("\n\n\033[93m[!] Signal Caught: Safely dismantling tunnel matrix. Bridge offline.\033[0m")
    except subprocess.CalledProcessError as e:
        print(f"\n  \033[91m[-] Tunnel failed to initialize: Host binary returned exit error code {e.returncode}.\033[0m")
    except Exception as e:
        print(f"\n  \033[91m[-] Engine layout error: {str(e)[:40]}\033[0m")
