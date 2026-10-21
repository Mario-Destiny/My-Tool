import json
import os
import asyncio
import aiohttp
from modules.logger import log_to_report

# We wrap the main routine inside a clean synchronous call so it interfaces with main.py perfectly
def run_username_recon(username):
    """Initializes the high-speed concurrent event pipeline loop."""
    asyncio.run(async_username_recon(username))

async def check_platform(session, name, url_template, username, headers):
    """Handles an independent concurrent web signature verification thread."""
    target_url = url_template.format(username)
    try:
        # aiohttp handles non-blocking HTTP requests asynchronously
        async with session.get(target_url, headers=headers, timeout=5, allow_redirects=False) as response:
            if response.status == 200:
                print(f"  \033[92m[+] Found Account: {name:<15} ➔ {target_url}\033[0m")
                log_to_report("username", username, f"Active Profile Discovered: {name} -> {target_url}")
                return 1
    except Exception:
        pass
    return 0

async def async_username_recon(username):
    print(f"\n\033[94m[*] Hunting Social Fingerprints for Username: {username}\033[0m")
    
    json_path = "platforms.json"
    if not os.path.exists(json_path):
        print(f"  \033[91m[!] Error: Core database file '{json_path}' missing.\033[0m")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        platforms = json.load(f)
        
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }
    
    print(f"\033[93m[➔] Database loaded. Launching parallel execution across {len(platforms)} global networks...\033[0m\n")
    
    # Open a single concurrent TCP connector session
    async with aiohttp.ClientSession() as session:
        # Build an execution list containing individual tracking tasks
        tasks = [
            check_platform(session, name, url_template, username, headers)
            for name, url_template in platforms.items()
        ]
        
        # Fire all tasks simultaneously and wait for the thread pool results
        results = await asyncio.gather(*tasks)
        found_profiles = sum(results)
        
    print(f"\n\033[94m[*] Asynchronous sweep complete. Tracked {found_profiles} verified links.\033[0m")
