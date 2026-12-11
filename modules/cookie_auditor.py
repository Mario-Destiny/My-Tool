# modules/cookie_auditor.py
import os
import requests
from urllib.parse import urlparse
from modules.logger import log_to_report

def run_cookie_auditor(target_domain):
    """
    Web Session Cookie Security Auditor Module.
    Establishes an automated handshake with a target domain to parse
    returned HTTP headers and verify the presence of secure cookie flags.
    """
    if not target_domain:
        print("\n\033[91m[!] Error: No active domain context configured to audit.\033[0m")
        return

    # Normalize the target string into a fully qualified URL path
    url = target_domain
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│    🍪 WEB SESSION COOKIE AUDITOR       │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print(f"  Target Domain Context: \033[93m{target_domain}\033[0m\n")

    print(f"\033[94m[*] Stage 1: Initializing request handshake to inspect header matrix...\033[0m")
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        # Execute request allowing redirects to capture final production session markers
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        
        # Pull down cookies returned via the response jar
        cookies = response.cookies
        
        if not cookies:
            print("  \033[93m[-] Notice: The root server did not return any tracking cookies during this handshake.\033[0m")
            print("  └── This may indicate session context is generated exclusively via internal application routes.")
            return

        print(f"  \033[92m[+] Discovered {len(cookies)} live cookies inside the response allocation jar.\033[0m\n")
        print("\033[94m[*] Stage 2: Parsing structural cookie attribute properties...\033[0m\n")

        # Cycle through every single cookie to check its defensive attributes
        for cookie in cookies:
            print(f"\033[96m[➔] Cookie Identity: Name='{cookie.name}'\033[0m")
            print(f"    ├── Domain Origin: {cookie.domain}")
            print(f"    └── Path Bound:   {cookie.path}")

            # 1. Inspect HttpOnly Flag (Mitigates Javascript XSS Extraction)
            if cookie.has_nonstandard_attr('HttpOnly') or getattr(cookie, 'HttpOnly', False) or 'httponly' in [k.lower() for k in cookie._rest.keys()]:
                print("    ├── \033[92m[PASS]\033[0m HttpOnly Flag detected. (Protected against XSS scraping)")
            else:
                print("    ├── \033[91m[FAIL]\033[0m HttpOnly Flag Missing! (Vulnerable to Client-Side Script Theft)")
                log_to_report("cookie_audit", target_domain, f"Missing HttpOnly on cookie: {cookie.name}")

            # 2. Inspect Secure Flag (Mitigates Plaintext Network Interception)
            if cookie.secure:
                print("    ├── \033[92m[PASS]\033[0m Secure Flag detected. (Enforced transmission over HTTPS only)")
            else:
                print("    ├── \033[91m[FAIL]\033[0m Secure Flag Missing! (Vulnerable to cleartext network sniffing)")
                log_to_report("cookie_audit", target_domain, f"Missing Secure on cookie: {cookie.name}")

            # 3. Inspect SameSite Attributes (Mitigates CSRF Request Tampering)
            samesite_attr = cookie._rest.get('SameSite', cookie._rest.get('samesite', 'None'))
            if samesite_attr.lower() in ['strict', 'lax']:
                print(f"    └── \033[92m[PASS]\033[0m SameSite Protection active: Status='{samesite_attr}'")
            else:
                print(f"    └── \033[91m[FAIL]\033[0m SameSite attribute is missing or set to '{samesite_attr}' (Vulnerable to Cross-Site Request Forgery)")
                log_to_report("cookie_audit", target_domain, f"Weak SameSite context on cookie: {cookie.name}")
            print()

        print("\033[95m[*] Web application cookie session audit sequence complete.\033[0m")

    except requests.exceptions.Timeout:
        print("  \033[91m[-] Error: Remote connection handshake timed out after 10 seconds.\033[0m")
    except requests.exceptions.ConnectionError:
        print("  \033[91m[-] Error: Could not resolve or establish a connection tunnel to the target host domain.\033[0m")
    except Exception as e:
        print(f"  \033[91m[-] Security auditor loop execution crashed: {str(e)[:50]}\033[0m")
