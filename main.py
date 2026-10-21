from modules.report_compiler import compile_final_report
import os
import sys
from modules.dns_recon import run_dns_recon
from modules.email_recon import run_email_recon
from modules.ip_intel import run_ip_intel
from modules.username_recon import run_username_recon

# Global Session Dictionary to store targets across modules
SESSION = {
    "target_domain": None,
    "target_email": None,
    "target_ip": None,
    "target_username": None,
    "verbose": False
}

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def set_target_menu():
    while True:
        clear()
        print("\033[94m┌────────────────────────────────────────┐\033[0m")
        print("\033[94m│         🎯 CONFIGURE TARGETS           │\033[0m")
        print("\033[94m└────────────────────────────────────────┘\033[0m")
        print(f"  [1] Target Domain :  \033[92m{SESSION['target_domain'] or 'Not Set'}\033[0m")
        print(f"  [2] Target Email  :  \033[92m{SESSION['target_email'] or 'Not Set'}\033[0m")
        print(f"  [3] Target Host IP:  \033[92m{SESSION['target_ip'] or 'Not Set'}\033[0m")
        print(f"  [4] Target Username: \033[92m{SESSION['target_username'] or 'Not Set'}\033[0m")
        print("  [5] Back to Main Menu")
        
        try:
            choice = input("\n\033[96m{Mãἅ⊰}\033[0m osint(target)> ").strip()
            if choice == "1":
                SESSION['target_domain'] = input("Enter target domain (e.g., target.com): ").strip()
            elif choice == "2":
                SESSION['target_email'] = input("Enter target email (e.g., admin@target.com): ").strip()
            elif choice == "3":
                SESSION['target_ip'] = input("Enter target IP (e.g., 8.8.8.8): ").strip()
            elif choice == "4":
                SESSION['target_username'] = input("Enter target username handle: ").strip()
            elif choice in ["5", "back"]:
                break
        except KeyboardInterrupt:
            break
def run_modules_menu():
    while True:
        clear()
        print("\033[91m┌────────────────────────────────────────┐\033[0m")
        print("\033[91m│         🛡️  OSINT TARGET MODULES        │\033[0m")
        print("\033[91m└────────────────────────────────────────┘\033[0m")
        print(f"  Active Domain:   \033[93m{SESSION['target_domain'] or 'NONE'}\033[0m")
        print(f"  Active Email :   \033[93m{SESSION['target_email'] or 'NONE'}\033[0m")
        print(f"  Active Host IP:  \033[93m{SESSION['target_ip'] or 'NONE'}\033[0m")
        print(f"  Active Username: \033[93m{SESSION['target_username'] or 'NONE'}\033[0m\n")
        print(" Run DNS Subdomain Enumeration")
        print(" Run Email Breach Check")
        print(" Run IP Intelligence Location Scan")
        print(" Run Username Social Fingerprint Finder")
        print(" Compile Final Executive Intel Report")  # <-- NEW SELECTION 5
        print(" Back to Main Menu")                   # <-- MOVED TO 6
        
        try:
            choice = input("\n\033[96m{Mãἅ⊰}\033[0m osint(modules)> ").strip()
            if choice == "1":
                if not SESSION['target_domain']:
                    input("\n\033[91m[!] Error: Set a target domain first.\033[0m Press Enter...")
                    continue
                run_dns_recon(SESSION['target_domain'])
                input("\nPress Enter to return to modules menu...")
                
            elif choice == "2":
                if not SESSION['target_email']:
                    input("\n\033[91m[!] Error: Set a target email first.\033[0m Press Enter...")
                    continue
                run_email_recon(SESSION['target_email'])
                input("\nPress Enter to return to modules menu...")

            elif choice == "3":
                if not SESSION['target_ip']:
                    input("\n\033[91m[!] Error: Set a target IP first.\033[0m Press Enter...")
                    continue
                run_ip_intel(SESSION['target_ip'])
                input("\nPress Enter to return to modules menu...")

            elif choice == "4":
                if not SESSION['target_username']:
                    input("\n\033[91m[!] Error: Set a target username handle first.\033[0m Press Enter...")
                    continue
                run_username_recon(SESSION['target_username'])
                input("\nPress Enter to return to modules menu...")

            elif choice == "5": # <-- NEW LOGIC ROUTE FOR COMPILER
                # Prioritize compiling whatever active target handle you just ran scans on
                active_target = SESSION['target_username'] or SESSION['target_domain'] or SESSION['target_ip'] or SESSION['target_email']
                if not active_target:
                    input("\n\033[91m[!] Error: Run a scan module to generate tracking context first.\033[0m Press Enter...")
                    continue
                compile_final_report(active_target)
                input("\nPress Enter to return to modules menu...")

            elif choice in ["6", "back"]:
                break
        except KeyboardInterrupt:
            break


def main():
    while True:
        clear()
        print("""\033[95m
 ═════════════════════════════════════════════
    SET-Style OSINT Command Line Framework
 ═════════════════════════════════════════════\033[0m
  [1] Configure Target Context
  [2] Select and Execute Modules
  [3] Exit Framework
 ═════════════════════════════════════════════""")
        try:
            choice = input("\033[96m{Mãἅ⊰}\033[0m osint> ").strip()
            if choice == "1":
                set_target_menu()
            elif choice == "2":
                run_modules_menu()
            elif choice == "3":
                print("\n\033[93m[!] Shutting down environment. Goodbye!\033[0m")
                sys.exit(0)
        except KeyboardInterrupt:
            print("\n\n\033[91m[!] Out of Bounds. Use Menu Option 3 to safely exit.\033[0m")
            input("Press Enter to continue...")

if __name__ == "__main__":
    main()
