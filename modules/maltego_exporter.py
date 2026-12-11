# modules/maltego_exporter.py
import os
import json
from modules.logger import log_to_report

def run_maltego_export(session_context):
    """
    Maltego Entity Graph Payload Exporter.
    Packages active framework session tracking contexts into a structured
    JSON graph payload schema ready for direct Maltego structural imports.
    """
    target_domain = session_context.get("target_domain")
    target_ip = session_context.get("target_ip")
    
    if not target_domain and not target_ip:
        print("\n\033[91m[!] Error: No active Domain or Host IP targets configured to export.\033[0m")
        return

    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│         🌐 MALTEGO PAYLOAD EXPORTER    │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    
    anchor = target_domain if target_domain else target_ip
    output_path = f"reports/MALTEGO_GRAPH_{anchor}.json"
    
    print(f"\033[94m[*] Packaging active entities for target seed: {anchor}...\033[0m")
    
    # Establish graph schema relationships
    graph_payload = {
        "graph_meta": {
            "engine": "SET-Style OSINT Framework",
            "export_version": "1.0",
            "seed_entity": anchor
        },
        "entities": [
            {
                "type": "maltego.Domain",
                "value": target_domain or "Not Mapped",
                "weight": 100
            },
            {
                "type": "maltego.IPv4Address",
                "value": target_ip or "Not Mapped",
                "weight": 90
            },
            {
                "type": "maltego.EmailAddress",
                "value": session_context.get("target_email") or "Not Mapped",
                "weight": 80
            },
            {
                "type": "maltego.Phrase",
                "value": session_context.get("target_username") or "Not Mapped",
                "label": "Target Username Handle"
            }
        ],
        "relationships": [
            {"source": "maltego.Domain", "target": "maltego.IPv4Address", "link_type": "ResolvesTo"},
            {"source": "maltego.Domain", "target": "maltego.EmailAddress", "link_type": "CorporateMailMX"}
        ]
    }
    
    try:
        # Ensure workspace reporting layout directory exists
        if not os.path.exists("reports"):
            os.makedirs("reports")
            
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(graph_payload, f, indent=4)
            
        print(f"\n\033[92m[+] Graph entities bundled successfully!\033[0m")
        print(f"  └── File Saved: \033[96m{output_path}\033[0m")
        print("\n[!] You can now import this file directly into Maltego's tabular data entry layout engine.")
        
        log_to_report("maltego_export", anchor, f"Generated relationship graph infrastructure schema: {output_path}")
        
    except Exception as e:
        print(f"  \033[91m[-] Export execution interrupted: {str(e)[:40]}\033[0m")
