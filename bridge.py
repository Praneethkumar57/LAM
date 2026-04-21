from flask import Flask, request, jsonify
from flask_cors import CORS
import socket
import subprocess
import os
import sys
import threading
import json
import time
import signal

app = Flask(__name__)
CORS(app)

discovered_rooms = {}
active_sessions = set()
current_server_pid = None

# ... (Keep your imports and active_sessions = set())

@app.route('/join-room', methods=['POST'])
def join_room():
    data = request.json
    room_ip = data.get("ip")
    nickname = data.get("nickname")

    if room_ip in active_sessions:
        return jsonify({
            "status": "Error", 
            "message": "You are already in this room."
        }), 403

    # Mark the room as joined
    active_sessions.add(room_ip)

    def watch_client_exit(ip, process):
        """Waits for the client process to close, then clears the session."""
        process.wait() # This blocks the thread until the window is closed
        if ip in active_sessions:
            active_sessions.remove(ip)
            print(f"DEBUG: User exited {ip}. Session cleared.")

    try:
        # Launch client.py
        cmd = f'echo "{nickname}" | python3 client.py {room_ip}'
        proc = subprocess.Popen(['bash', '-c', cmd])

        # Start a thread to watch this specific process
        threading.Thread(target=watch_client_exit, args=(room_ip, proc), daemon=True).start()
        
        return jsonify({"status": "Success", "message": "Joined room successfully"})
    except Exception as e:
        if room_ip in active_sessions:
            active_sessions.remove(room_ip)
        return jsonify({"status": "Error", "message": str(e)}), 500
        

def discovery_listener():
    """Background thread that listens for UDP broadcasts from servers."""
    scanner = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    scanner.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    scanner.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    # Binding to port 5555 for general background listener
    scanner.bind(('0.0.0.0', 5555)) 
    scanner.settimeout(2.0)
    
    print("DEBUG: Discovery Listener started and waiting for broadcasts...")

    while True:
        try:
            data, addr = scanner.recvfrom(1024)
            print(f"DEBUG: Broadcast received from {addr}")
            
            message = json.loads(data.decode())
            discovered_rooms[addr[0]] = {
                "title": message.get("title", "Unknown"),
                "ip": addr[0]
            }
        except (socket.timeout, json.JSONDecodeError):
            continue 
        except Exception as e:
            print(f"DEBUG: Error in listener: {e}")

if not os.environ.get("WERKZEUG_RUN_MAIN"):
    thread = threading.Thread(target=discovery_listener, daemon=True)
    thread.start()

@app.route('/get-rooms', methods=['GET'])
def get_rooms():
    # Returns a flat list for React
    return jsonify(list(discovered_rooms.values()))
    
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

@app.route('/create-room', methods=['POST'])
def create_room():
    global current_server_pid
    data = request.json
    ip = get_local_ip()
    title = data.get("title", "Unnamed Room")
    duration = data.get("duration", "10")
    
    cmd = f'printf "{title}\\n{duration}\\n" | python3 server.py {ip}; exec bash'
    
    # Using start_new_session to allow clean group-killing
    proc = subprocess.Popen(
        ['gnome-terminal', '--', 'bash', '-c', cmd],
        start_new_session=True 
    )
    
    current_server_pid = proc.pid # Store locally
    return jsonify({"status": "Server Started", "pid": proc.pid})
    

@app.route('/stop-server', methods=['POST'])
def stop_server():
    data = request.json
    pid = data.get("pid")
    if pid:
        try:
            # Kill the entire process group (Terminal + Python)
            os.killpg(os.getpgid(pid), signal.SIGINT)
            time.sleep(1) # Give OS time to release the port
            return jsonify({"status": "Stopped"})
        except Exception as e:
            return jsonify({"status": "Error", "message": str(e)}), 500
    return jsonify({"status": "No PID found"})
    

@app.route('/server-status', methods=['GET'])
def server_status():
    """Checks if the previously started server PID is still active."""
    global current_server_pid
    if current_server_pid is None:
        return jsonify({"active": False})
    
    try:
        # Signal 0 checks if the process exists without killing it
        os.kill(current_server_pid, 0)
        return jsonify({"active": True, "pid": current_server_pid})
    except (OSError, ProcessLookupError):
        current_server_pid = None
        return jsonify({"active": False})
        

@app.route('/discover', methods=['GET'])
def discover():
    # CLEAR the old rooms so stopped servers don't show up
    global discovered_rooms
    discovered_rooms = {} 
    
    scanner = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    scanner.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    scanner.settimeout(3.0) 
    
    try:
        scanner.bind(('0.0.0.0', 5556))
        print("DEBUG: Active scan started on port 5556...")
        
        end_time = time.time() + 3.0
        while time.time() < end_time:
            try:
                data, addr = scanner.recvfrom(1024)
                parts = data.decode('utf-8').split(':')
                
                if parts[0] == "ROOM_DISCOVERY":
                    _, title, ip, tl = parts
                    discovered_rooms[ip] = {
                        "title": title,
                        "ip": ip,
                        "timer": tl
                    }
                    print(f"DEBUG: Found {title} at {ip}")
            except socket.timeout:
                break
    except Exception as e:
        print(f"DEBUG: Scan Error: {e}")
    finally:
        scanner.close()

    # Return only what was found in the LAST 3 seconds
    return jsonify(list(discovered_rooms.values()))

if __name__ == '__main__':
    app.run(port=5000, debug=True, use_reloader=False)
