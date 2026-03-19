
import os

log_path = r"C:\Users\indhu\OneDrive\Documents\Desktop\CareLink\server_log.txt"
if os.path.exists(log_path):
    # Try reading with different encodings
    for encoding in ['utf-16le', 'utf-16', 'utf-8', 'latin-1']:
        try:
            with open(log_path, 'r', encoding=encoding) as f:
                content = f.read()
                if "Traceback" in content or "ERROR" in content:
                    print(f"--- LOG CONTENT ({encoding}) ---")
                    # Print the last 2000 characters to see the latest errors
                    print(content[-5000:])
                    break
        except Exception as e:
            continue
else:
    print("Log file not found.")
