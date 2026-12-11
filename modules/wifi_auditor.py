# modules/wifi_auditor.py
import os
import subprocess
from modules.logger import log_to_report

def run_wifi_auditor():
    """
    Local Wireless Profile & Saved Password Auditor.
    Queries native system interfaces to extract stored network profiles.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│      📶 WIRELESS SECURITY AUDITOR      │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print("\033[94m[*] Querying host system configuration for saved network keys...\033[0m\n")

    try:
        # Fixed: Splitting parameters into a clean execution list array
        cmd_profiles = ["cmd.exe", "/c", "netsh wlan show profiles"]
        result_profiles = subprocess.run(cmd_profiles, capture_output=True, text=True, errors='ignore')
        
        profiles = []
        for line in result_profiles.stdout.split('\n'):
            if "All User Profile" in line:
                profile_name = line.split(":")[1].strip()
                profiles.append(profile_name)

        if not profiles:
            print("\033[91m[-] No saved wireless infrastructure profiles detected on host machine.\033[0m")
            return

        print(f"\033[92m[+] Discovered {len(profiles)} Registered Wireless Networks:\033[0m")
        print("─" * 50)
        
        for name in profiles:
            # Fixed: Properly handling string variable padding into the array parameters
            cmd_key = ["cmd.exe", "/c", f'netsh wlan show profile name="{name}" key=clear']
            result_key = subprocess.run(cmd_key, capture_output=True, text=True, errors='ignore')
            
            password = "❌ [NO PASSWORD / OPEN NETWORK]"
            for line in result_key.stdout.split('\n'):
                if "Key Content" in line:
                    password = line.split(":")[1].strip()
                    break
            
            print(f" 📡 \033[93mSSID:\033[0m {name:<20} │ \033[92mKEY:\033[0m {password}")
            log_to_report("wifi_auditor", name, "Extracted profile metadata signature")

        print("─" * 50)

    except Exception as e:
        print(f"\033[91m[-] System query interrupted: {str(e)}\033[0m")
