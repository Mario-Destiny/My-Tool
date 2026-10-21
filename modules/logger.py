import os
from datetime import datetime

def log_to_report(target_type, target_value, data_line):
    """
    Appends discovered open-source intelligence records into a localized 
    session report file categorized by target vector.
    """
    report_dir = "reports"
    
    # Ensure a dedicated reports directory exists in your project workspace
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        
    report_file = os.path.join(report_dir, f"osint_report_{target_value}.txt")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    with open(report_file, "a", encoding="utf-8") as f:
        # If the file is brand new, write an authentic header frame
        if os.path.getsize(report_file) == 0:
            f.write(f"" + "="*50 + f"\n")
            f.write(f" 🛡️  AUTOMATED INTEL ANALYSIS REPORT: {target_value}\n")
            f.write(f" Generated: {timestamp}\n")
            f.write(f"" + "="*50 + f"\n\n")
            
        f.write(f"[{timestamp}] [{target_type.upper()}] {data_line}\n")
