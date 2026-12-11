import re
import json
import os
import hashlib
import asyncio
from datetime import datetime, timezone
import aiohttp
import dns.resolver
from modules.logger import log_to_report

DISPOSABLE_DOMAINS = {
    "mailinator.com", "guerrillamail.com", "temp-mail.org", "10minutemail.com",
    "yopmail.com", "throwawaymail.com", "tempmail.com", "trashmail.com",
    "getnada.com", "dispostable.com", "sharklasers.com"
}

def validate_and_check_dns(email):
    """Stage 1: Validates syntax, checks disposable domains, and queries MX/SPF records."""
    print("\n\033[93m[➔] Stage 1: Technical Validation & Mail Infrastructure (DNS/MX)...\033[0m")
    
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_regex, email):
        print("  \033[91m[-] Invalid email address syntax.\033[0m")
        return False, None

    domain = email.split("@")[-1].lower()
    is_disposable = domain in DISPOSABLE_DOMAINS

    print(f"  ├── Syntax Status:    \033[92mVALID\033[0m")
    print(f"  ├── Target Domain:    {domain}")
    print(f"  ├── Disposable/Temp:  {'\033[91mYES (Burner Domain)\033[0m' if is_disposable else '\033[92mNO (Standard Provider)\033[0m'}")

    mx_records = []
    try:
        answers = dns.resolver.resolve(domain, "MX")
        mx_records = sorted([(r.preference, str(r.exchange).rstrip('.')) for r in answers])
        top_mx = ", ".join([mx[1] for mx in mx_records[:2]])
        print(f"  └── Mail Servers (MX): \033[92m{top_mx}\033[0m")
        log_to_report("email_recon", email, f"Domain: {domain} | Disposable: {is_disposable} | MX: {top_mx}")
        return True, domain
    except Exception:
        print("  └── Mail Servers (MX): \033[91mNone found (Domain cannot receive mail)\033[0m")
        log_to_report("email_recon", email, f"Domain: {domain} | MX: None found")
        return False, domain

async def check_identity_and_age(session, email, headers):
    """Stage 2: Extracts public identity details and estimates minimum account age."""
    print("\n\033[93m[➔] Stage 2: Identity Footprint & Minimum Age Estimation...\033[0m")
    timestamps = []
    found_any = False

    # 1. Gravatar JSON Matrix
    email_hash = hashlib.md5(email.strip().lower().encode("utf-8")).hexdigest()
    gravatar_url = f"https://gravatar.com{email_hash}.json"
    try:
        async with session.get(gravatar_url, headers=headers, timeout=6) as resp:
            if resp.status == 200:
                data = await resp.json()
                entries = data.get("entry", [])
                if entries:
                    entry = entries[0]
                    display_name = entry.get("displayName", "Not Provided")
                    profile_url = entry.get("profileUrl", "N/A")
                    print(f"  ├── \033[92m[+] Gravatar Profile:\033[0m {display_name} ({profile_url})")
                    log_to_report("email_recon", email, f"Gravatar Found: {display_name} | {profile_url}")
                    found_any = True
    except Exception:
        pass

    # 2. Duolingo Public Metadata (Often exposes exact account creation timestamp)
    duo_url = f"https://duolingo.com{email}"
    try:
        async with session.get(duo_url, headers=headers, timeout=6) as resp:
            if resp.status == 200:
                data = await resp.json()
                users = data.get("users", [])
                if users:
                    u = users[0]
                    username = u.get("username", "Unknown")
                    created_ts = u.get("creationDate")
                    if created_ts:
                        dt = datetime.fromtimestamp(created_ts, tz=timezone.utc).strftime("%Y-%m-%d")
                        timestamps.append((dt, "Duolingo"))
                        print(f"  ├── \033[92m[+] Duolingo Handle:\033[0m  @{username} (Created: {dt})")
                    else:
                        print(f"  ├── \033[92m[+] Duolingo Handle:\033[0m  @{username}")
                    log_to_report("email_recon", email, f"Duolingo Handle: @{username}")
                    found_any = True
    except Exception:
        pass

    # 3. GitHub Public User API (Exposes exact created_at ISO date)
    gh_url = f"https://github.com{email}+in:email"
    try:
        async with session.get(gh_url, headers=headers, timeout=6) as resp:
            if resp.status == 200:
                data = await resp.json()
                items = data.get("items", [])
                if items:
                    gh_login = items[0].get("login")
                    user_api = f"https://github.com{gh_login}"
                    async with session.get(user_api, headers=headers, timeout=6) as u_resp:
                        if u_resp.status == 200:
                            u_data = await u_resp.json()
                            created_at = u_data.get("created_at", "")[:10]
                            if created_at:
                                timestamps.append((created_at, "GitHub"))
                            print(f"  ├── \033[92m[+] GitHub Account:\033[0m   @{gh_login} (Created: {created_at or 'Unknown'})")
                            log_to_report("email_recon", email, f"GitHub Profile: @{gh_login} (Created: {created_at})")
                            found_any = True
    except Exception:
        pass

    # 4. Google Account & Public Calendar Check (GHunt-style passive check)
    if email.lower().endswith("@gmail.com") or email.lower().endswith("@googlemail.com"):
        gcal_url = f"https://google.com{email}/public/basic.ics"
        try:
            async with session.get(gcal_url, headers=headers, timeout=6) as g_resp:
                if g_resp.status == 200:
                    ics_text = await g_resp.text()
                    cal_name = "Public Google Calendar Active"
                    for line in ics_text.splitlines():
                        if line.startswith("X-WR-CALNAME:"):
                            cal_name = line.split(":", 1)[1].strip()
                            break
                    print(f"  ├── \033[92m[+] Google Account:\033[0m   VERIFIED ACTIVE (Calendar: {cal_name})")
                    log_to_report("email_recon", email, f"Google Account Verified via Public Calendar: {cal_name}")
                    found_any = True
                else:
                    print("  ├── \033[96m[i] Google Ecosystem:\033[0m @gmail.com address (Public Calendar private/unexposed)")
        except Exception:
            pass

    if timestamps:
        timestamps.sort(key=lambda x: x[0])
        oldest_date, source = timestamps[0]
        print(f"  └── \033[96m[🕒] Earliest Verified Account Footprint:\033[0m {oldest_date} (via {source})")
        log_to_report("email_recon", email, f"Earliest Account Footprint: {oldest_date} ({source})")
    elif not found_any:
        print("  └── No public Gravatar, GitHub, or timestamped metadata exposed.")
    else:
        print("  └── Exact creation timestamp not exposed on matched public profiles.")

async def probe_single_platform(session, name, config, email, base_headers):
    """Probes an individual platform signature and returns status: HIT, MISS, or BLOCKED."""
    method = config.get("method", "GET").upper()
    url = config.get("url", "").format(email=email)
    match_type = config.get("match_type")
    match_value = config.get("match_value")
    category = config.get("category", "General")
    note = config.get("note", "Account registered")

    req_headers = dict(base_headers)
    if config.get("referer"):
        req_headers["Referer"] = config["referer"]

    try:
        if method == "GET":
            req_ctx = session.get(url, headers=req_headers, timeout=8)
        elif method == "POST":
            payload = {config.get("payload_key", "email"): email}
            req_ctx = session.post(url, data=payload, headers=req_headers, timeout=8)
        elif method == "POST_JSON":
            payload = {config.get("payload_key", "email"): email}
            req_ctx = session.post(url, json=payload, headers=req_headers, timeout=8)
        else:
            return {"status": "BLOCKED", "name": name, "reason": "Unsupported method"}

        async with req_ctx as resp:
            if resp.status in (403, 429, 503):
                return {"status": "BLOCKED", "name": name, "reason": f"HTTP {resp.status} WAF/RateLimit"}

            matched = False
            if match_type == "status_code":
                if resp.status == match_value:
                    matched = True
                elif resp.status == config.get("not_found_status", 404):
                    return {"status": "MISS", "name": name}
                else:
                    return {"status": "BLOCKED", "name": name, "reason": f"HTTP {resp.status}"}

            elif match_type == "text_contains":
                text = await resp.text()
                if resp.status >= 400 and resp.status != 404:
                    return {"status": "BLOCKED", "name": name, "reason": f"HTTP {resp.status}"}
                matched = (str(match_value) in text)

            elif match_type in ("json_key_false", "json_key_true", "json_count_gt_zero", "json_status_code", "json_list_not_empty"):
                try:
                    data = await resp.json(content_type=None)
                    if match_type == "json_key_false":
                        matched = (data.get(match_value) is False)
                    elif match_type == "json_key_true":
                        matched = (data.get(match_value) is True)
                    elif match_type == "json_count_gt_zero":
                        matched = (int(data.get(match_value, 0)) > 0)
                    elif match_type == "json_status_code":
                        matched = (data.get("status") == match_value)
                    elif match_type == "json_list_not_empty":
                        val = data.get(match_value, [])
                        matched = (isinstance(val, list) and len(val) > 0)
                except Exception:
                    return {"status": "BLOCKED", "name": name, "reason": f"Non-JSON response (HTTP {resp.status})"}

            if matched:
                return {"status": "HIT", "name": name, "category": category, "note": note}
            return {"status": "MISS", "name": name}

    except asyncio.TimeoutError:
        return {"status": "BLOCKED", "name": name, "reason": "Request Timeout"}
    except Exception as e:
        return {"status": "BLOCKED", "name": name, "reason": str(e)[:30]}

def run_holehe_scan(email):
    """Runs the Holehe 120+ site async engine via trio with per-module fault isolation."""
    import trio
    import httpx
    from holehe.core import import_submodules, get_functions, launch_module

    async def _safe_launch(website, email, client, out):
        try:
            await launch_module(website, email, client, out)
        except Exception:
            pass

    async def _execute():
        modules = import_submodules("holehe.modules")
        websites = get_functions(modules)
        out = []
        client = httpx.AsyncClient(timeout=10.0)
        try:
            async with trio.open_nursery() as nursery:
                for website in websites:
                    nursery.start_soon(_safe_launch, website, email, client, out)
        finally:
            await client.aclose()
        return out

    return trio.run(_execute)

async def scan_email_platforms(session, email, headers):
    """Stage 3: Runs 120+ Holehe site checks + custom gaming/app signatures."""
    print("\n\033[93m[➔] Stage 3: Scanning 120+ Apps, Websites & Gaming Platforms...\033[0m")

    # Part A: Holehe 120+ Global Apps & Services
    print("  ├── [*] Querying 120+ verified app & website endpoints (Holehe Engine)...")
    try:
        holehe_results = await asyncio.to_thread(run_holehe_scan, email)
        confirmed = [r for r in holehe_results if r.get("exists") is True]
        rate_limited = [r for r in holehe_results if r.get("rateLimit") is True]

        if confirmed:
            print(f"  ├── \033[92m[+] CONFIRMED ACCOUNTS ({len(confirmed)}):\033[0m")
            for item in sorted(confirmed, key=lambda x: x.get("name", "")):
                site_name = item.get("name", "Unknown")
                domain = item.get("domain", "")
                extra = []
                if item.get("emailrecovery"):
                    extra.append(f"Recovery: {item['emailrecovery']}")
                if item.get("phoneNumber"):
                    extra.append(f"Phone: {item['phoneNumber']}")
                extra_str = f" ({', '.join(extra)})" if extra else ""
                print(f"  │   ├── \033[92m[✓] {site_name:<18}\033[0m ({domain}){extra_str}")
                log_to_report("email_recon", email, f"[APP/SITE] {site_name} ({domain}){extra_str}")
        else:
            print("  ├── \033[93m[!] Holehe Engine returned 0 confirmed matches.\033[0m")

        if rate_limited:
            print(f"  ├── \033[90m[i] {len(rate_limited)} endpoints rate-limited this sweep.\033[0m")
    except Exception as e:
        print(f"  ├── \033[91m[!] Holehe sweep error: {str(e)[:50]}\033[0m")

    # Part B: Custom Gaming & Niche Signatures from email_platforms.json
    json_path = "email_platforms.json"
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            platforms = json.load(f)
        gaming_only = {k: v for k, v in platforms.items() if v.get("category") == "Gaming"}
        tasks = [
            probe_single_platform(session, name, cfg, email, headers)
            for name, cfg in gaming_only.items()
        ]
        results = await asyncio.gather(*tasks)
        hits = [r for r in results if r["status"] == "HIT"]
        for hit in hits:
            print(f"  ├── [\033[96m{hit['category']}\033[0m] \033[92m{hit['name']}\033[0m ➔ {hit['note']}")
            log_to_report("email_recon", email, f"[{hit['category']}] {hit['name']} -> {hit['note']}")

    print("  └── [✓] Multi-engine platform enumeration complete.")

async def async_email_recon(email):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*"
    }
    async with aiohttp.ClientSession() as session:
        await check_identity_and_age(session, email, headers)
        await scan_email_platforms(session, email, headers)

def generate_handle_candidates(email):
    """Generates smart username candidates from a long or compound email prefix."""
    raw = email.split("@")[0].lower()
    candidates = [raw]

    # 1. Strip trailing digits (e.g., destiny001 -> destiny)
    no_digits = re.sub(r"\d+$", "", raw)
    if no_digits and no_digits not in candidates:
        candidates.append(no_digits)

    # 2. Split on separators (., _, -)
    parts = [p for p in re.split(r"[._-]+", no_digits) if len(p) >= 3]
    for p in parts:
        if p not in candidates:
            candidates.append(p)
    if len(parts) >= 2:
        joined = "".join(parts)
        underscored = "_".join(parts)
        for v in (joined, underscored):
            if v not in candidates:
                candidates.append(v)

    # 3. For long unbroken strings (>11 chars), split around the midpoint
    if len(no_digits) > 11 and len(parts) <= 1:
        mid = len(no_digits) // 2
        first_half = no_digits[:mid]
        second_half = no_digits[mid:]
        for chunk in (first_half, second_half):
            if len(chunk) >= 4 and chunk not in candidates:
                candidates.append(chunk)

    return candidates[:6]

def run_email_recon(email=None):
    """Main entry point for the upgraded 4-Stage Email OSINT Engine."""
    if not email:
        email = input("\nEnter target email address (e.g., user@domain.com): ").strip()

    if not email:
        print("\033[91m[-] Error: No email provided.\033[0m")
        return

    print(f"\n\033[94m[*] Initiating 4-Stage Deep Email Recon on: {email}\033[0m")

    # Stage 1: Sync DNS & Syntax Validation
    is_valid, _ = validate_and_check_dns(email)
    if not is_valid:
        print("\n\033[91m[!] Halting deep scan: Invalid email or unreachable mail domain.\033[0m")
        return

    # Stages 2 & 3: Async Identity, Age & App/Gaming Enumeration
    asyncio.run(async_email_recon(email))

    # Stage 4: Smart Username Pivot
    candidates = generate_handle_candidates(email)
    print("\n\033[93m[➔] Stage 4: Smart Username Pivot Candidates\033[0m")
    for idx, handle in enumerate(candidates, 1):
        tag = " (Exact Prefix)" if idx == 1 else " (Smart Variant)"
        print(f"  ├── [{idx}] \033[96m{handle}\033[0m{tag}")
    print("  └── [A] Scan ALL candidate handles across platforms.json")

    choice = input("\nSelect handle number to pivot (1-{0}, A for all, or Enter to skip): ".format(len(candidates))).strip().lower()
    if choice:
        try:
            from modules.username_recon import run_username_recon
            if choice == "a":
                for handle in candidates:
                    run_username_recon(handle)
            elif choice.isdigit() and 1 <= int(choice) <= len(candidates):
                run_username_recon(candidates[int(choice) - 1])
            else:
                print("\033[93m[*] Skipping username pivot.\033[0m")
        except Exception as e:
            print(f"\033[91m[-] Could not launch username_recon: {e}\033[0m")

    print("\n\033[94m[*] Email reconnaissance sequence completed & logged to reports/.\033[0m")
