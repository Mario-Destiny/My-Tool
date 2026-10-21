import dns.resolver
from modules.logger import log_to_report

def run_dns_recon(domain):
    """
    Advanced Domain Infrastructure Footprinting Engine.
    Resolves subdomains and extracts corporate MX (Mail Server) 
    and TXT (Security/SPF) configurations.
    """
    print(f"\n\033[94m[*] Initiating Deep Infrastructure Recon on: {domain}\033[0m")
    
    # ─── STAGE 1: MAIL EXCHANGER (MX) ROUTING EXTRACTION ───
    print("\n\033[93m[➔] Stage 1: Auditing Corporate MX Mail Server Routing...\033[0m")
    try:
        mx_answers = dns.resolver.resolve(domain, 'MX')
        for rdata in mx_answers:
            mx_server = str(rdata.exchange).strip(".")
            log_line = f"Mail Exchange Server Mapped: {mx_server} (Priority: {rdata.preference})"
            print(f"  \033[92m[+] {log_line}\033[0m")
            log_to_report("domain_mx", domain, log_line)
    except Exception:
        print("  \033[91m[-] No public MX mail server routes discovered or connection timed out.\033[0m")

    # ─── STAGE 2: SECURITY POLICY (TXT) EXTRACTION ───
    print("\n\033[93m[➔] Stage 2: Extracting TXT Records & Spoofing Safeguards...\033[0m")
    try:
        txt_answers = dns.resolver.resolve(domain, 'TXT')
        for rdata in txt_answers:
            txt_string = str(rdata)
            print(f"  \033[92m[+] Found TXT Record: {txt_string}\033[0m")
            
            # Actively flag anti-spoofing policies for the report
            if "v=spf1" in txt_string:
                print(f"    └── \033[96m[🛡️ SPF POLICY] Mapped Send Authorities: {txt_string}\033[0m")
                log_to_report("domain_spf", domain, f"SPF Policy Discovered: {txt_string}")
            else:
                log_to_report("domain_txt", domain, f"Raw TXT Config: {txt_string}")
    except Exception:
        print("  \033[91m[-] No public TXT/SPF records exposed on this host root.\033[0m")

    # ─── STAGE 3: ACTIVE SUBDOMAIN BRUTE FORCE ───
    print("\n\033[93m[➔] Stage 3: Resolving Subdomain Assets...\033[0m")
    common_subdomains = ["www", "mail", "remote", "blog", "webmail", "server", "vpn", "dev", "api", "shop"]
    found_subdomains = 0
    
    for sub in common_subdomains:
        target_host = f"{sub}.{domain}"
        try:
            answers = dns.resolver.resolve(target_host, 'A')
            for rdata in answers:
                log_line = f"Active Subdomain Asset: {target_host} ➔ IP: {rdata}"
                print(f"  \033[92m[+] {log_line}\033[0m")
                log_to_report("domain_sub", domain, log_line)
                found_subdomains += 1
        except Exception:
            continue
            
    print(f"\n\033[94m[*] Infrastructure map complete. Subdomains tracked: {found_subdomains}\033[0m")
