# modules/trufflehog_history.py
import os
import re
import requests
from modules.logger import log_to_report

def run_trufflehog_scan(username):
    """
    TruffleHog Deep History Verification Suite.
    Queries the developer log APIs to trace structural commit streams.
    """
    if not username:
        print("\n\033[91m[!] Error: No active username configured to scan commit history.\033[0m")
        return

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         🐗 TRUFFLEHOG DEEP HISTORY      │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print(f"  Target User History: \033[93m{username}\033[0m\n")

    HISTORICAL_SIGNATURES = {
        "RSA Private Key Frame": r"-----BEGIN RSA PRIVATE KEY-----",
        "Encrypted Private Key Frame": r"-----BEGIN EC PRIVATE KEY-----",
        "Stripe Secret API Key": r"sk_live_[0-9a-zA-Z]{24}",
        "GitHub Personal Access Token": r"ghp_[0-9a-zA-Z]{36}"
    }

    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        print(f"\033[94m[*] Stage 1: Indexing past deployment commit streams for '{username}'...\033[0m")
        
        # 1. FIXED PRIMARY ENDPOINT URL
        repos_url = f"https://api.github.com/users/{username}/repos"
        response = requests.get(repos_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"  \033[91m[-] TruffleHog history map failed. Endpoint profile restricted or unavailable.\033[0m")
            return
            
        repos = response.json()
        if not repos or not isinstance(repos, list):
            print("  \033[91m[-] No public commit historical streams available for this target.\033[0m")
            return
            
        print(f"  \033[92m[+] Found {len(repos)} codebase timelines. Auditing recent commit histories...\033[0m\n")
        
        for repo in repos[:3]:
            repo_name = repo.get("name")
            print(f"\033[93m[➔] Unrolling Commit Logs for Repo: {repo_name}\033[0m")
            
            # 2. FIXED INTERNAL COMMITS LOOP URL
            commits_url = f"https://api.github.com/repos/{username}/{repo-name}/commits"
            commits_resp = requests.get(commits_url, headers=headers, timeout=5)
            
            if commits_resp.status_code == 200:
                commits = commits_resp.json()
                if isinstance(commits, list):
                    print(f"  ├── Retrieved {len(commits[:10])} historical changesets to unpack.")
                    
                    for commit_node in commits[:10]:
                        commit_meta = commit_node.get("commit", {})
                        commit_msg = commit_meta.get("message", "")
                        author_meta = commit_meta.get("author", {})
                        author_name = author_meta.get("name", "Unknown")
                        sha_hash = commit_node.get("sha", "")[:8]
                        
                        if any(kw in commit_msg.lower() for kw in ["remove secret", "fix key", "password", "config", "token"]):
                            print(f"  │   └── \033[96m[!] Suspicious Commit Message Found [{sha_hash}]:\033[0m {commit_msg} (Author: {author_name})")
                        
                        for key_name, pattern in HISTORICAL_SIGNATURES.items():
                            if re.search(pattern, commit_msg):
                                alert_line = f"TruffleHog Signature Match! {key_name} exposed in commit message [{sha_hash}] in {repo_name}"
                                print(f"  │         \033[91m[!] CRITICAL CONTEXT: {alert_line}\033[0m")
                                log_to_report("trufflehog_history", username, alert_line)
                                
        print("\n\033[95m[*] TruffleHog history verification sweep complete.\033[0m")

    except Exception as e:
        print(f"  \033[91m[!] TruffleHog module tracking interrupted: {str(e)[:50]}\033[0m")
