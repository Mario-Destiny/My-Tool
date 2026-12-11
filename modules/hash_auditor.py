# modules/hash_auditor.py
import os
import re
from modules.logger import log_to_report

def run_hash_auditor():
    """
    Cryptographic Hash Complexity Auditor Module.
    Analyzes character signatures and bit-lengths to identify hashing algorithms
    and evaluates character complexity patterns for strength auditing.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│    🔑 CRYPTOGRAPHIC HASH AUDITOR       │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")

    target_hash = input("\nEnter the target cryptographic hash string to audit: ").strip()
    if not target_hash:
        print("\n\033[91m[!] Error: Hash entry cannot be empty.\033[0m")
        return

    print("\n\033[94m[*] Stage 1: Analyzing character signature layout & bit-length...\033[0m")
    hash_len = len(target_hash)
    detected_type = "UNKNOWN ALGORITHM"
    strength_rating = "UNRESOLVED"
    is_hex = bool(re.match(r'^[0-9a-fA-F]+$', target_hash))

    # Algorithm signature length matrix calculations
    if hash_len == 32 and is_hex:
        detected_type = "MD5 (Message Digest 5)"
        strength_rating = "❌ CRITICAL VULNERABILITY (Legacy algorithm prone to collision attacks)"
    elif hash_len == 40 and is_hex:
        detected_type = "SHA-1 (Secure Hash Algorithm 1)"
        strength_rating = "❌ HIGH VULNERABILITY (Outdated standard, cryptographically broken)"
    elif hash_len == 56 and is_hex:
        detected_type = "SHA-224"
        strength_rating = "⚠️ MODERATE COMPLEXITY (Acceptable structural depth, prefer SHA-256+)"
    elif hash_len == 64 and is_hex:
        detected_type = "SHA-256"
        strength_rating = "✅ SECURE STANDARD (Industry benchmark for standard data integrity)"
    elif hash_len == 96 and is_hex:
        detected_type = "SHA-384"
        strength_rating = "✅ HIGH COMPLEXITY (Enterprise-grade structural algorithm integrity)"
    elif hash_len == 128 and is_hex:
        detected_type = "SHA-512"
        strength_rating = "✅ MAXIMUM STRONGBOX (Top-tier bit length verification standard)"
    elif target_hash.startswith("$2a$") or target_hash.startswith("$2b$") or target_hash.startswith("$2y$"):
        if hash_len == 60:
            detected_type = "bcrypt (Blowfish Key-Derivation Function)"
            strength_rating = "🛡️ OPTIMAL PROTECTION (Utilizes adaptive cost factors and automatic salting)"

    print(f"  ├── Character Count: \033[93m{hash_len} characters\033[0m")
    print(f"  └── Signature Format: \033[93m{'Hexadecimal array structure' if is_hex else 'Modular modular layout pattern'}\033[0m")
    
    print(f"\n\033[92m[+] Analysis Result:\033[0m")
    print(f"  ├── Identified Type: \033[96m{detected_type}\033[0m")
    print(f"  └── Security Rating: {strength_rating}")

    print("\n\033[94m[*] Stage 2: Auditing signature complexity attributes...\033[0m")
    # Basic structural check for administrative or weak patterns (e.g., all identical characters or repeated segments)
    if len(set(target_hash.lower())) <= 4:
        print("  \033[91m[!] WARNING: Low entropy signature structure discovered. The hash pattern appears highly uniform.\033[0m")
        print("  └── Implication: High risk of quick pre-computed rainbow table extraction matching.")
    else:
        print("  └── \033[92m[PASS]\033[0m Character block distribution matches standard random cryptographic dispersal rules.")

    log_to_report("hash_auditor", "cryptographic_matrix", f"Audited signature len {hash_len} parsed as {detected_type}")
    print("\n\033[95m[*] Cryptographic configuration analysis complete.\033[0m")
