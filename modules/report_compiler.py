# modules/report_compiler.py
import os
from datetime import datetime

def compile_final_report(target_value):
    """
    Advanced Executive Report Compiler.
    Parses structural multi-vector log tags into an organized,
    professional Markdown Intelligence Dossier.
    """
    log_file = f"reports/osint_report_{target_value}.txt"
    output_report = f"reports/INTEL_DOSSIER_{target_value}.md"
    
    if not os.path.exists(log_file):
        print(f"\n\033[91m[!] No log entries found to compile for target: {target_value}\033[0m")
        return

    print(f"\n\033[93m[➔] Compiling executive intelligence dossier for: {target_value}...\033[0m")
    
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            log_entries = f.readlines()
            
        # Categorized lists to group findings cleanly
        mx_records = []
        spf_records = []
        subdomains = []
        open_ports = []         # <-- NEW INSTANCE MATRIX MAPPED
        other_footprints = []
        
        # Parse the raw background logs into clean categorical matrices
        for entry in log_entries:
            if entry.strip() and entry.startswith("["):
                try:
                    # Parse format: [Timestamp] [MODULE_TAG] Log details...
                    parts = entry.split("] ", 2)
                    timestamp = parts[0].replace("[", "").strip()
                    module_tag = parts[1].replace("[", "").strip()
                    finding = parts[2].strip()
                    
                    if module_tag == "DOMAIN_MX":
                        mx_records.append(finding)
                    elif module_tag == "DOMAIN_SPF":
                        spf_records.append(finding)
                    elif module_tag == "DOMAIN_SUB":
                        subdomains.append((timestamp, finding))
                    elif module_tag == "TARGET_PORTS":  # <-- NEW EXTRACTION ROUTE
                        open_ports.append((timestamp, finding))
                    else:
                        other_footprints.append((timestamp, module_tag, finding))
                except Exception:
                    continue

        # Build the top-level Markdown presentation structure
        md_content = [
            f"# 🛡️ OSINT THREAT INTELLIGENCE DOSSIER",
            f"**Target Signature Vector:** `{target_value}`  ",
            f"**Compilation Timestamp:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
            f"**Framework Engine:** SET-Style Command Line Interface  ",
            f"\n---\n",
            f"## 📊 EXECUTIVE SUMMARY ANALYSIS",
            f"Total raw reconnaissance checkpoints mapped: **{len(log_entries)}**\n",
        ]
        
        # Section 1: Mail Infrastructure
        if mx_records:
            md_content.append("## 📧 CORPORATE MAIL INFRASTRUCTURE MAPPING\n")
            for mx in mx_records:
                md_content.append(f"*   {mx}")
            md_content.append("\n")

        # Section 2: Security Configurations
        if spf_records:
            md_content.append("## 🛡️ DOMAIN ANTI-SPOOFING SAFEGUARDS (TXT/SPF)\n")
            for spf in spf_records:
                md_content.append(f"*   **Policy Mapped:** `{spf}`")
            md_content.append("\n")

        # Section 3: Active Subdomains Table
        if subdomains:
            md_content.append("## 🌐 DISCOVERED TARGET SUBDOMAIN ASSETS\n")
            md_content.append("| Timestamp | Active Subdomain & IP Resolution |")
            md_content.append("| :--- | :--- |")
            for ts, sub in subdomains:
                md_content.append(f"| {ts} | {sub} |")
            md_content.append("\n")

        # Section 4: Live Open Network Service Ports (NEW PRISTINE BLOCK STRUCTURE)
        if open_ports:
            md_content.append("## 📡 OPEN NETWORK SERVICE PORTS MAP\n")
            md_content.append("| Observation Timestamp | Validated Active Endpoint Infrastructure Service |")
            md_content.append("| :--- | :--- |")
            for ts, port_data in open_ports:
                md_content.append(f"| {ts} | `{port_data}` |")
            md_content.append("\n")

        # Section 5: General Footprints (Usernames, IP locations, etc.)
        if other_footprints:
            md_content.append("## 🔎 ADDITIONAL DIGITAL FOOTPRINTS MAPPED\n")
            md_content.append("| Timestamp | Vector Category | Discovered Target Footprint Anchor |")
            md_content.append("| :--- | :--- | :--- |")
            for ts, tag, find in other_footprints:
                md_content.append(f"| {ts} | `{tag.lower()}` | {find} |")
                
        md_content.append(f"\n\n---\n*End of automated reconnaissance report dossier. Generated via internal OSINT Toolkit Engine.*")
        
        # Write out the pristine markdown report
        if not os.path.exists("reports"):
            os.makedirs("reports")
            
        with open(output_report, "w", encoding="utf-8") as out:
            out.write("\n".join(md_content))
            
        print(f"  \033[92m[+] Dossier built successfully! Saved to: {output_report}\033[0m")
        
    except Exception as e:
        print(f"  \033[91m[!] Compilation failed: {str(e)}\033[0m")
