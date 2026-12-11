# modules/gitrob_miner.py
import os
import requests
from modules.logger import log_to_report

def run_gitrob_miner(username):
    """
    Gitrob Public Organization Recon Miner Module.
    Scrapes public repository tree structures to flag sensitive filenames,
    private key signatures, and exposed backup storage patterns.
    """
    if not username:
        print("\n\033[91m[!] Error: No active organization/username configured to mine.\033[0m")
        return

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         🤖 GITROB RECON MINER           │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print(f"  Target Workspace: \033[93m{username}\033[0m\n")

    # High-risk Gitrob signature patterns for sensitive filenames
    HIGH_RISK_EXTENSIONS = [".pem", ".pkcs12", ".p12", ".pfx", ".key", ".crt", ".id_rsa", ".pub", ".ovpn"]
    HIGH_RISK_NAMES = ["config.xml", "database.yml", "credentials", "secret_token.rb", "wp-config.php", "connections.json"]

    print(f"\033[94m[*] Stage 1: Harvesting public repository trees for target signature...\033[0m")
    api_url = f"https://github.com/{username}/repos"
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(api_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"  \033[91m[-] Gitrob signature tracking failed. Endpoint profile may be private.\033[0m")
            return
            
        repos = response.json()
        if not repos:
            print("  \033[91m[-] No public storage assets discovered on this account profile.\033[0m")
            return
            
        print(f"  \033[92m[+] Discovered {len(repos)} repositories to audit for high-risk filenames.\033[0m\n")
        
        # Mine the repositories (Cap at top 5 to protect execution speeds)
        for repo in repos[:5]:
            repo_name = repo.get("name")
            print(f"\033[93m[➔] Mapping asset inventory signatures for: {repo_name}\033[0m")
            
            # Request the top-level directory tree structure from GitHub API
            tree_url = f"https://github.com/{username}/{repo_name}/contents"
            tree_response = requests.get(tree_url, headers=headers, timeout=5)
            
            if tree_response.status_code == 200:
                files = tree_response.json()
                
                # Check each file asset name in the directory tree
                for file_asset in files:
                    filename = file_asset.get("name", "")
                    file_ext = os.path.splitext(filename)[1].lower()
                    
                    # Match against extensions or names
                    is_suspicious = False
                    reason = ""
                    
                    if file_ext in HIGH_RISK_EXTENSIONS:
                        is_suspicious = True
                        reason = f"Exposed Security Certificate/Key Extension ({file_ext})"
                    elif filename.lower() in HIGH_RISK_NAMES:
                        is_suspicious = True
                        reason = f"Known Configuration/Secret Storage Vector File"
                        
                    if is_suspicious:
                        alert_msg = f"Gitrob Match Found in {repo_name} ➔ {filename} ({reason})"
                        print(f"  \033[91m[!] CRITICAL: {alert_msg}\033[0m")
                        log_to_report("gitrob_recon", username, alert_msg)
                        
        print("\n\033[95m[*] Gitrob intelligence collection sequence complete.\033[0m")

    except Exception as e:
        print(f"  \033[91m[!] Gitrob analysis sequence crashed: {str(e)[:50]}\033[0m")
