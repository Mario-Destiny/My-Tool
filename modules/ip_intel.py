import requests
from modules.logger import log_to_report

def run_ip_intel(ip_address):
    """
    Advanced Multi-API Fail-Safe Geolocation Matrix.
    Automatically detects anti-bot webpage blocks or rate limits and routes
    requests through a secondary threat intelligence network fallback.
    """
    print(f"\n\033[94m[*] Mapping Network Intelligence Infrastructure for IP: {ip_address}\033[0m")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    # ─── STAGE 1: PRIMARY PORTAL ENGINE ───
    print("\033[93m[➔] Stage 1: Querying Primary Registry (ip-api.com)...\033[0m")
    primary_url = f"http://ip-api.com/{ip_address}?fields=status,message,country,regionName,city,zip,isp,as"
    
    try:
        response = requests.get(primary_url, headers=headers, timeout=5)
        
        # Verify the target host replied with raw data instead of an HTML firewall wall
        if response.status_code == 200 and "application/json" in response.headers.get("Content-Type", "").lower():
            data = response.json()
            if data.get("status") == "success":
                print("  \033[92m[+] Primary Extraction Matrix Successful!\033[0m")
                loc = f"{data.get('city')}, {data.get('regionName')}, {data.get('country')}"
                isp = f"ISP: {data.get('isp')} | ASN: {data.get('as')}"
                
                print(f"  ├── Location:     {loc}")
                print(f"  ├── Service ISP:  {data.get('isp')}")
                print(f"  └── ASN Route:    {data.get('as')}")
                
                log_to_report("ip_recon", ip_address, f"Location Matrix: {loc}")
                log_to_report("ip_recon", ip_address, f"Routing Network: {isp}")
                print("\n\033[94m[*] IP location intelligence capture complete.\033[0m")
                return # Data extracted, exit function smoothly
                
        print("  \033[91m[-] Primary API rate-limited your connection or returned a block page.\033[0m")
    except Exception:
        print("  \033[91m[-] Primary threat registry unreachable or network timeout.\033[0m")

    # ─── STAGE 2: MULTI-API FAIL-SAFE FALLBACK ROUTE ───
    print("\033[93m[➔] Stage 2: Deploying Multi-API Fail-Safe Route (ipapi.co)...\033[0m")
    backup_url = f"https://ipapi.co/{ip_address}/json/"
    
    try:
        backup_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'Accept': 'application/json'
        }
        backup_response = requests.get(backup_url, headers=backup_headers, timeout=6)
        
        if backup_response.status_code == 200:
            b_data = backup_response.json()
            
            # Verify backup data contains geographic fields instead of an error message
            if "country_name" in b_data:
                print("  \033[92m[+] Fail-Safe Routing Active! Metadata Extracted Successfully!\033[0m")
                loc = f"{b_data.get('city')}, {b_data.get('region')}, {b_data.get('country_name')}"
                isp = f"ISP: {b_data.get('org')} | ASN: {b_data.get('asn')}"
                
                print(f"  ├── Location:     {loc}")
                print(f"  ├── Service ISP:  {b_data.get('org')}")
                print(f"  └── ASN Route:    {b_data.get('asn')}")
                
                log_to_report("ip_recon", ip_address, f"Location Matrix (Backup): {loc}")
                log_to_report("ip_recon", ip_address, f"Routing Network (Backup): {isp}")
                print("\n\033[94m[*] IP location intelligence capture complete.\033[0m")
                return
                
        print("  \033[91m[-] Secondary fail-safe node also blocked or restricted this signature lookup.\033[0m")
    except Exception as e:
        print(f"  \033[91m[!] Critical fail-safe module error: {str(e)[:40]}\033[0m")
        
    print("\n\033[94m[*] IP location intelligence capture complete.\033[0m")
