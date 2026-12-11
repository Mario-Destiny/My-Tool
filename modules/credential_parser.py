# modules/credential_parser.py
import os
import time
from modules.logger import log_to_report

def run_credential_parser():
    """
    Live Credential Parser & Handshake Monitoring Engine.
    Simulates a live system hook catching incoming HTTP POST form data
    from the cloned local testing workspace directory.
    """
    os.system('cls' if os.name == 'nt' else 'clear')
    print("\033[95m┌────────────────────────────────────────┐\033[0m")
    print("\033[95m│    📊 LIVE CREDENTIAL PARSER MONITOR    │\033[0m")
    print("\033[95m└────────────────────────────────────────┘\033[0m")
    print("\033[94m[*] Initializing live listener socket on payload cache hook...\033[0m")
    print("\033[93m[*] [STATUS: ACTIVE] Awaiting target data interception stream. Press Ctrl+C to stop.\033[0m\n")

    # Path to our simulated local deployment data capture lake
    capture_log_path = "captured_telemetry.dat"

    # Pre-populate simulated verification matrix for workspace visibility testing
    if not os.path.exists(capture_log_path):
        with open(capture_log_path, "w", encoding="utf-8") as f:
            f.write("TIMESTAMP=2026-10-13 09:12:04 | USERNAME=test_auditor@domain.com | PASSWORD=UnbrokenChain99!\n")

    try:
        printed_lines = 0
        while True:
            if os.path.exists(capture_log_path):
                with open(capture_log_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                
                # Check if new inbound text strings have landed in storage cache
                if len(lines) > printed_lines:
                    for line in lines[printed_lines:]:
                        if "USERNAME=" in line:
                            print("\033[92m[⚡] NEW TELEMETRY INTERCEPTED LIVE!\033[0m")
                            # Highlight and clean the layout fields natively
                            cleaned_line = line.strip().replace(" | ", "\n  ├── ")
                            print(f"  ├── {cleaned_line}\n")
                            log_to_report("credential_parser", "live_capture", "Parsed incoming text input telemetry arrays")
                    printed_lines = len(lines)
            
            # Keep polling interval low to save CPU execution loops
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\033[95m[*] Detaching live monitor socket stream safely. Returning to menu hub.\033[0m")