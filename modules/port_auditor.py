# modules/port_auditor.py
import os
import subprocess
from modules.logger import log_to_report

def run_port_auditor():
    """
    Local Socket & Service Auditor Module.
    Enumerates open listening ports natively to identify active service gaps.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│    🔍 LOCAL SOCKET & SERVICE AUDITOR   │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print("\033[94m[*] Enumerating active listening network sockets on host...\033[0m\n")

    try:
        # Use native Linux system monitoring tool to fetch listening tcp/udp sockets
        cmd = ["ss", "-tulpn", "sport", "=", ":"]
        result = subprocess.run(cmd, capture_output=True, text=True, errors='ignore')
        
        # Parse the raw console rows cleanly
        lines = result.stdout.strip().split('\n')
        
        if len(lines) <= 1:
            print("\033[92m[+] Perfect Hygiene! No open listening ports detected on this interface.\033[0m")
            return

        print("\033[93m[!] ACTIVE NETWORK SOCKET CONFIGURATION MAP:\033[0m")
        print("─" * 70)
        print(f" {'PROTO':<6} │ {'LOCAL ADDRESS:PORT':<25} │ {'PROCESS/SERVICE INFO'}")
        print("─" * 70)

        # Skip the header row and iterate over the sockets
        for line in lines[1:]:
            parts = line.split()
            if len(parts) >= 5:
                proto = parts[0]
                local_addr = parts[4]
                
                # Try to extract the process name safely if available
                process_info = "Unknown Service / Background Daemon"
                if len(parts) >= 6:
                    process_info = parts[5].replace('"', '')

                print(f"  {proto:<5} │ {local_addr:<25} │ {process_info}")
                log_to_report("port_auditor", local_addr, f"Detected active socket using protocol {proto}")

        print("─" * 70)
        print("\033[94m[*] Audit complete. Verify that all active services align with your deployment rules.\033[0m")

    except Exception as e:
        print(f"\033[91m[-] Socket query interrupted: {str(e)}\033[0m")
