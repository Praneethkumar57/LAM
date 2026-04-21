import socket
import json
import time

def silent_scan():
    rooms = []
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.settimeout(2.0)
    
    # Bind to port 5556 to match your server's current broadcast port
    sock.bind(('', 5556)) 
    
    end_time = time.time() + 2.0
    while time.time() < end_time:
        try:
            data, addr = sock.recvfrom(1024)
            parts = data.decode('utf-8').split(':')
            if parts[0] == "ROOM_DISCOVERY":
                # Format: ROOM_DISCOVERY:title:ip:tl
                _, title, ip, tl = parts
                room_data = {"title": title, "ip": ip, "timer": tl}
                if room_data not in rooms:
                    rooms.append(room_data)
        except socket.timeout:
            break
            
    sock.close()
    # Print the final list as JSON so the Bridge can read it
    print(json.dumps(rooms))

if __name__ == "__main__":
    silent_scan()
