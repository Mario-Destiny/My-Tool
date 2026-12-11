# modules/port_scanner.py
import socket
import threading
import os
from modules.logger import log_to_report

def run_port_scan(target_ip, target_domain=None):
    """
    Advanced Multi-Threaded Port Scanner Module.
    Interfaces perfectly with session variables and automatically logs 
    findings through the core logger platform.
    """
    if not target_ip:
        print("\n\033[91m[!] Error: No target IP available for scanning.\033[0m")
        return

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[94m┌────────────────────────────────────────┐\033[0m")
    print("\033[94m│         📡 INTERACTIVE PORT SCANNER     │\033[0m")
    print("\033[94m└────────────────────────────────────────┘\033[0m")
    print(f"  Target Host IP: \033[93m{target_ip}\033[0m")
    if target_domain:
        print(f"  Target Context: \033[93m{target_domain}\033[0m")
    print()
    
    print("  [1] Fast Scan (Common Core Ports: 21, 22, 25, 53, 80, 443, 8080, etc.)")
    print("  [2] Comprehensive Scan (Standard Range 1-1024)")
    print("  [3] Custom Range Selection")
    
    try:
        choice = input("\n\033[96m{Mãἅ⊰}\033[0m osint(ports)> ").strip()
    except KeyboardInterrupt:
        return

    ports_to_scan = []
    if choice == "1":
        ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 1433, 3306, 3389, 8080, 8443]
    elif choice == "2":
        ports_to_scan = list(range(1, 1025))
    elif choice == "3":
        try:
            custom_range = input("  Enter target range (e.g., 20-80): ").strip()
            start, end = map(int, custom_range.split('-'))
            ports_to_scan = list(range(start, end + 1))
        except ValueError:
            print("\n  \033[91m[-] Invalid format. Defaulting to Core Fast Scan.\033[0m")
            ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 1433, 3306, 3389, 8080, 8443]
    else:
        print("\n  [-] Invalid option selected. Canceling scan sequence.")
        return

    print(f"\n\033[94m[*] Spawning background connection worker threads against {target_ip}...\033[0m\n")
    
    open_ports = []
    threads = []
    
    # Prioritize anchoring the log filename to the domain value, fallback to the bare IP
    log_anchor = target_domain if target_domain else target_ip

    def scan_worker(ip, port):
        """Internal worker executing non-blocking raw socket handshakes."""
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)  # Optimizes wait intervals for unresponsive nodes
        result = s.connect_ex((ip, port))
        if result == 0:
            open_ports.append(port)
            print(f"  \033[92m[+] Port {port:<5} ➔ OPEN\033[0m")
            # Log using a standard module tag so our compiler reads it seamlessly
            log_to_report("target_ports", log_anchor, f"Discovered Open Network Port Gateway: {port}")
        s.close()

    # Launch tracking sweeps concurrently
    for port in ports_to_scan:
        t = threading.Thread(target=scan_worker, args=(target_ip, port))
        threads.append(t)
        t.start()

    # Re-sync threads with the application timeline
    for t in threads:
        t.join()

    print("\n\033[94m[*] Infrastructure service verification cycle complete.\033[0m")
    print(f"  Total open service access gateways validated: \033[92m{len(open_ports)}\033[0m")
