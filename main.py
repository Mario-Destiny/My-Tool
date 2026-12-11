# main.py
import os
import sys
from modules.delivery_hub import run_delivery_hub_menu
from modules.wifi_auditor import run_wifi_auditor
from modules.port_auditor import run_port_auditor
from modules.compliance_shield import run_compliance_shield
from modules.account_auditor import run_account_auditor
from modules.dns_recon import run_dns_recon
from modules.username_recon import run_username_recon
from modules.email_recon import run_email_recon
from modules.email_analyzer import run_email_analyzer

# Centralized global session context configuration registry
SESSION_CONTEXT = {
    "target_domain": None,
    "active_logs_directory": "logs/",
    "verbose_debug": False
}

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    print("\033[95m" + r"""
 ┌──────────────────────────────────────────────┐
 │    ⚡ SHIELD-OPERATOR CENTRAL DEFENSIVE HUB   │
 └──────────────────────────────────────────────┘
    """ + "\033[0m")

def run_passive_osint_menu():
    """Sub-menu for Passive Intelligence Gathering Modules."""
    while True:
        clear()
        print("\033[94m" + r"""
 ┌──────────────────────────────────────────────┐
 │    🛰️  PASSIVE INTELLIGENCE GATHERING SUITE   │
 └──────────────────────────────────────────────┘
        """ + "\033[0m")
        current_target = SESSION_CONTEXT["target_domain"] or "NOT CONFIGURED"
        print(f" [🎯] ACTIVE DOMAIN CONTEXT: \033[93m{current_target}\033[0m\n")

        print(" [1] Deep Email Recon Engine (Apps, Gaming, Age & MX) \033[92m[UPGRADED]\033[0m")
        print(" [2] Username Social Footprint Hunter")
        print(" [3] Domain DNS & Infrastructure Recon")
        print(" [4] Domain Email Pattern Analyzer")
        print(" [0] Return to Master Hub")

        sub_choice = input("\n\033[94m{OSINT}⊰\033[0m recon-suite> ").strip()

        if sub_choice == "1":
            run_email_recon()
            input("\nPress Enter to return to OSINT Suite...")
        elif sub_choice == "2":
            username = input("\nEnter target username handle: ").strip()
            if username:
                run_username_recon(username)
            input("\nPress Enter to return to OSINT Suite...")
        elif sub_choice == "3":
            domain = SESSION_CONTEXT["target_domain"] or input("\nEnter target domain (e.g., example.com): ").strip()
            if domain:
                run_dns_recon(domain)
            input("\nPress Enter to return to OSINT Suite...")
        elif sub_choice == "4":
            domain = SESSION_CONTEXT["target_domain"] or input("\nEnter target domain (e.g., example.com): ").strip()
            if domain:
                run_email_analyzer(domain)
            input("\nPress Enter to return to OSINT Suite...")
        elif sub_choice in ["0", "back", "exit"]:
            break
        else:
            print("\033[91m[-] Invalid selection. Try again.\033[0m")
            input("\nPress Enter to continue...")

def run_main_hub():
    """Primary orchestration router loop for the defensive utility framework."""
    while True:
        clear()
        print_banner()

        current_target = SESSION_CONTEXT["target_domain"] or "NOT CONFIGURED"
        print(f" [⚙️] SYSTEM STATUS: ACTIVE  │  [🎯] TARGET DOMAIN: \033[93m{current_target}\033[0m\n")

        print(" [1] Initialize Global Domain Target Variable")
        print(" [2] Launch Passive Intelligence Gathering Suites \033[92m[ACTIVE]\033[0m")
        print(" [3] Enter Advanced Deployment & Delivery Hub")
        print(" [4] Run Stored Wi-Fi Profile Security Auditor")
        print(" [5] Run Network Socket & Service Auditor")
        print(" [6] Run Anti-Malware Compliance Shield")
        print(" [7] Run System Integrity & Account Auditor")
        print(" [8] Safe Terminal Exit & Session Dismantle")

        choice = input("\n\033[95m{Hub}⊰\033[0m master-root> ").strip()

        if choice == "1":
            domain = input("\nEnter target evaluation domain (e.g., corporate.com): ").strip()
            domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
            if domain:
                SESSION_CONTEXT["target_domain"] = domain
                print(f"\033[92m[+] Target session variable updated successfully to: {domain}\033[0m")
            else:
                print("\033[91m[-] Error: Invalid input parameter string matching.\033[0m")
            input("\nPress Enter to return to Hub...")

        elif choice == "2":
            run_passive_osint_menu()

        elif choice == "3":
            run_delivery_hub_menu(SESSION_CONTEXT)

        elif choice == "4":
            run_wifi_auditor()
            input("\nPress Enter to return to Hub...")

        elif choice == "5":
            run_port_auditor()
            input("\nPress Enter to return to Hub...")

        elif choice == "6":
            run_compliance_shield()
            input("\nPress Enter to return to Hub...")

        elif choice == "7":
            run_account_auditor()
            input("\nPress Enter to return to Hub...")

        elif choice in ["8", "exit", "quit"]:
            clear()
            print("\033[93m[*] Flushing terminal memory space matrices... Safe shutdown complete.\033[0m")
            sys.exit(0)
        else:
            print("\033[91m[-] Invalid option pointer selection. Try again.\033[0m")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    if not os.path.exists(SESSION_CONTEXT["active_logs_directory"]):
        os.makedirs(SESSION_CONTEXT["active_logs_directory"])
    run_main_hub()
