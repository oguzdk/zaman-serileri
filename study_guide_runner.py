import http.server
import socketserver
import webbrowser
import threading
import sys
import os

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

def start_server():
    # Try different ports if 8080 is busy
    global PORT
    for port in range(PORT, PORT + 10):
        try:
            handler = Handler
            with socketserver.TCPServer(("", port), handler) as httpd:
                PORT = port
                print(f"\n[ENM316 Study Guide] Server started at http://localhost:{PORT}")
                print("Press Ctrl+C to stop the server.\n")
                httpd.serve_forever()
                break
        except OSError:
            continue
    else:
        print("Error: Could not find an open port.")
        sys.exit(1)

if __name__ == "__main__":
    # Start server in a background thread so we can open browser and handle KeyboardInterrupt gracefully
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # Give the server a moment to start, then open the browser
    import time
    time.sleep(1)
    webbrowser.open(f"http://localhost:{PORT}/study_guide.html")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down ENM316 Study Guide server. Good luck in your final exam!")
