# modules/gitleaks_vault.py
import os
import re
import requests
from modules.logger import log_to_report

def run_gitleaks_scan(username):
    """
    High-Entropy Secrets & Vault Auditor Module.
    Queries the official GitHub Developer API endpoints securely.
    """
    if not username:
        print("\n\033[91m[!] Error: No active username configured to scan public code trees.\033[0m")
        return

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         🔑 GITLEAKS SECRETS AUDITOR     │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print(f"  Target User Profile: \033[93m{username}\033[0m\n")

    SECRET_PATTERNS = {
        "AWS API Key": r"AKIA[0-9A-Z]{16}",
        "Generic Secret/Password": r"(password|passwd|secret|private_key|database_url)\s*=\s*['\"][^'\"]{6,}\b",
        "Slack Token": r"xoxb-[0-9]{11}-[0-9]{12}-[a-zA-Z0-9]{24}",
        "Google API Key": r"AIza[0-9A-Za-z-_]{35}"
    }

    print(f"\033[94m[*] Stage 1: Querying developer API endpoints for repos owned by '{username}'...\033[0m")
    # CRITICAL FIX: Point directly to the true developer endpoint api node
    api_url = f"https://github.com/{username}/repos"
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(api_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"  \033[91m[-] GitHub API returned code {response.status_code}. Target may be invalid or restricted.\033[0m")
            return
            
        repos = response.json()
        if not repos or not isinstance(repos, list):
            print("  \033[91m[-] No public repositories discovered on this profile configuration.\033[0m")
            return
            
        print(f"  \033[92m[+] Discovered {len(repos)} repositories to audit.\033[0m\n")
        
        for repo in repos[:5]: 
            repo_name = repo.get("name")
            default_branch = repo.get("default_branch", "main")
            print(f"\033[93m[➔] Scanning Repository: {repo_name}\033[0m")
            
            files_to_check = ["config.py", "settings.py", "main.py", ".env", "app.js"]
            
            for file in files_to_check:
                # Raw files are served via ://githubusercontent.com
                raw_url = f"https://://githubusercontent.com/{username}/{repo_name}/{default_branch}/{file}"
                file_resp = requests.get(raw_url, headers=headers, timeout=5)
                
                if file_resp.status_code == 200:
                    content = file_resp.text
                    lines = content.split('\n')
                    
                    for line_num, line in enumerate(lines, 1):
                        for name, regex in SECRET_PATTERNS.items():
                            if re.search(regex, line, re.IGNORECASE):
                                alert_msg = f"Potential {name} leaked in {repo_name}/{file} on Line {line_num}"
                                print(f"  \033[91m[!] ALERT: {alert_msg}\033[0m")
                                log_to_report("git_leaks", username, alert_msg)
                                
        print("\n\033[95m[*] Code asset audit sequence complete.\033[0m")

    except Exception as e:
        print(f"  \033[91m[!] Network verification error: {str(e)[:50]}\033[0m")
