# modules/account_auditor.py
import os
import subprocess
from modules.logger import log_to_report

def run_account_auditor():
    """
    Local System Integrity & Account Policy Auditor.
    Enumerates host administrative group profiles and local password complexity baselines.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│     📜 USER ACCESS & ACCOUNT AUDITOR    │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print("\033[94m[*] Parsing local user security accounts and group membership databases...\033[0m\n")

    try:
        # Cross-subsystem loop querying the host Windows local user database
        cmd_users = ["cmd.exe", "/c", "net user"]
        result_users = subprocess.run(cmd_users, capture_output=True, text=True, errors='ignore')
        
        print("\033[92m[+] Discovered Local Host Identity Accounts:\033[0m")
        print("─" * 65)
        
        # Clean up and layout the raw net user response lines text strings natively
        user_lines = [line.strip() for line in result_users.stdout.split('\n') if line.strip()]
        for line in user_lines:
            if not line.startswith("User accounts for") and not line.startswith("───") and not line.startswith("The command completed"):
                print(f" 👤 \033[94mSYSTEM USER PROFILE:\033[0m {line}")
        
        print("─" * 65)
        
        # 2. Audit local password enforcement constraints and minimum complexity lengths
        print("\033[93m[*] Querying operating system password complexity and lifespans...\033[0m")
        cmd_accounts = ["cmd.exe", "/c", "net accounts"]
        result_accounts = subprocess.run(cmd_accounts, capture_output=True, text=True, errors='ignore')
        
        print("─" * 65)
        print("\033[92m[+] LOCAL PASSWORD CONFIGURATION CHECKLIST:\033[0m")
        
        for line in result_accounts.stdout.split('\n'):
            if "Minimum password length" in line:
                val = line.split(":")[-1].strip()
                status = "\033[92m✅ SAFE\033[0m" if int(val) >= 8 else "\033[91m🚨 WEAK / COMPLEXITY RISK\033[0m"
                print(f"  ├── Minimum Password Length Requirement: {val} characters ({status})")
            elif "Maximum password age" in line:
                val = line.split(":")[-1].strip()
                print(f"  ├── Password Expiration Rotation Clock : {val} Days")
                
        print("─" * 65)
        log_to_report("account_auditor", "localhost", "Executed comprehensive system identity policy verification check")
        print("\033[94m[+] Account hygiene check complete. Telemetry snapshot logged to activity database.\033[0m")

    except Exception as e:
        print(f"\033[91m[-] Identity center query tracking failed: {str(e)}\033[0m")
