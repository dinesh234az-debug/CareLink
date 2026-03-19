import os
import sys
import threading
import time
import webbrowser
import socket
from app import create_app

def get_local_ip():
    try:
        # Create a dummy socket to find the local IP address
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def start_flask(app):
    # Disable development server warning banner for a cleaner console
    cli = sys.modules['flask.cli']
    cli.show_server_banner = lambda *x: None
    # Use 0.0.0.0 to listen on all interfaces
    app.run(host='0.0.0.0', port=5001, debug=False, use_reloader=False)

def main():
    print("Starting CareLink Hospital Management System...")
    app = create_app()

    # 1. Start Flask in the background
    threading.Thread(target=start_flask, args=(app,), daemon=True).start()

    # 2. Give Flask a split second to bind to the port
    time.sleep(1)

    # 3. Launch the default system browser in "App Mode" (removes URL bar/tabs typically on Edge/Chrome)
    url = "http://127.0.0.1:5001/"
    local_ip = get_local_ip()
    mobile_url = f"http://{local_ip}:5001/"

    # OS-specific browsers paths for App Mode
    chrome_path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    edge_path = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe"
    
    import subprocess
    if os.path.exists(chrome_path):
        subprocess.Popen([chrome_path, f"--app={url}"])
    elif os.path.exists(edge_path):
        subprocess.Popen([edge_path, f"--app={url}"])
    else:
        webbrowser.open(url)

    print(f"\nCareLink Desktop launched successfully!")
    print(f"URL: {url}")
    print(f"\n>>> MOBILE ACCESS <<<")
    print(f"To access CareLink from your mobile, connect to the same Wi-Fi and open:")
    print(f"  {mobile_url}")
    print(f"----------------------\n")
    
    # 4. Keep main thread alive so background Flask thread continues running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down CareLink...")
        sys.exit(0)

if __name__ == "__main__":
    main()
