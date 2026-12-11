# modules/link_masker.py
import os
from modules.logger import log_to_report

def run_link_masker():
    """
    Multi-Layer Link Masking & Obfuscation Controller.
    Takes a raw generated tunnel endpoint and structures a masked URL payload
    utilizing nested user-info routing definitions to hide the true host path.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         🔗 MULTI-LAYER LINK MASKER     │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")

    # Collect core layout variables from the operator
    raw_tunnel = input("\nEnter your raw Tunnel URL (e.g., ://trycloudflare.com): ").strip()
    if not raw_tunnel:
        print("\n\033[91m[!] Error: Tunnel endpoint URL input cannot be empty.\033[0m")
        return

    # Clean protocol prefixes out of the input string if typed
    raw_tunnel = raw_tunnel.replace("https://", "").replace("http://", "")

    print("\nSelect a Trusted Authority Domain Template to mask behind:")
    print("  [1] google.com (Search Portal Mirror)")
    print("  [2] ://microsoft.com (Enterprise Cloud Auth)")
    print("  [3] netflix.com (Streaming Services Engine)")
    print("  [4] Custom Domain Mapping")
    
    choice = input("\n\033[96m{Mãἅ⊰}\033[0m osint(mask-template)> ").strip()
    
    mask_domain = "https://google.com"
    if choice == "2":
        mask_domain = "https://://microsoft.com"
    elif choice == "3":
        mask_domain = "https://netflix.com"
    elif choice == "4":
        custom = input("Enter custom domain base to mask behind (e.g., paypal.com): ").strip()
        if custom:
            mask_domain = "https://" + custom.replace("https://", "").replace("http://", "")

    social_pretext = input("Enter a social engineering path tag (e.g., -login-secure, -verify-account): ").strip()
    # Normalize dash padding configurations
    if social_pretext and not social_pretext.startswith("-"):
        social_pretext = "-" + social_pretext

    print("\n\033[94m[*] Constructing multi-layered link obfuscation vector layers...\033[0m")

    # The Structural Obfuscation Trick:
    # Most web browsers parse text before an '@' symbol as a username parameter,
    # meaning everything up until that point is visually prominent but the browser
    # actually drops it and connects straight to the domain name trailing the symbol.
    masked_payload = f"{mask_domain}{social_pretext}@{raw_tunnel}"

    print(f"\n\033[92m[+] Link Masking Output Complete!\033[0m")
    print(f"  └── Masked Vector link: \033[96m{masked_payload}\033[0m")
    print("\n[!] Note: Modern browser interpretation behaviors vary; always verify parsing paths locally.")
    
    log_to_report("link_masker", raw_tunnel, f"Generated masked URL string: {masked_payload}")
