"""import socket
import threading
import sys
import time  # Required for the beacon sleep
from cryptography.fernet import Fernet

# --- ENCRYPTION SETUP ---
KEY = b'6u0_vT7-0X_Z6v8W-G_pX_X7Pz6J5v8B3u0_vT7-0X_=' 
cipher = Fernet(KEY)

# Server setup
if len(sys.argv) > 1:
    IP_ADDRESS = sys.argv[1] 
else:
    IP_ADDRESS = input("Enter the IP address to host: ") 

ROOM_TITLE = input("Enter the Room Title/Topic: ")

PORT = 5555 
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM) 
server.bind((IP_ADDRESS, PORT)) 
server.listen() 

client_data = {} 

# --- NEW FUNCTIONS ---

def discovery_beacon():
    beacon_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    beacon_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    discovery_msg = f"ROOM_DISCOVERY:{ROOM_TITLE}:{IP_ADDRESS}".encode('utf-8')
    
    while True:
        try:
            # Broadcast on port 5556 for discovery.py to find
            beacon_sock.sendto(discovery_msg, ('<broadcast>', 5556))
        except Exception as e:
            print(f"Beacon error: {e}")
        time.sleep(3) 

def admin_console():
    print("--- Admin Console Active ---")
    print("Commands: 'list' (show users), 'kick <ip:port>' (remove user)")
    while True:
        cmd = input("Admin> ")
        if cmd == "list":
            print(f"Connected Clients ({len(client_data)}):")
            for addr in client_data.keys():
                print(f" - {addr}")
        elif cmd.startswith("kick "):
            try:
                target = cmd.split(" ")[1]
                remove_client(target)
            except IndexError:
                print("Usage: kick <ip:port>")

# --- EXISTING LOGIC ---

def broadcast(message, sender_socket=None):
    for addr_str, sock in list(client_data.items()): 
        if sock != sender_socket: 
            try:
                sock.send(message) 
            except:
                remove_client(addr_str) 

def remove_client(addr_str):
    if addr_str in client_data: 
        sock = client_data[addr_str] 
        try:
            kick_msg = cipher.encrypt("KICKED: Removed by admin.".encode('ascii'))
            sock.send(kick_msg)
            sock.close() 
        except:
            pass
        del client_data[addr_str] 
        print(f"\n[DISCONNECTED] Removed {addr_str}") 

def handle_client(sock, addr_str):
    
    while True:
        try:
            message = sock.recv(1024) 
            if not message: break 
            broadcast(message, sock) 
        except:
            break
    remove_client(addr_str) 

# --- STARTING THE SERVER ---

# 1. Start Beacon (UDP)
threading.Thread(target=discovery_beacon, daemon=True).start()

# 2. Start Admin Console
threading.Thread(target=admin_console, daemon=True).start()

print(f"Server listening on {IP_ADDRESS}:{PORT}...")

# 3. Main Connection Loop
while True:
    client_sock, address = server.accept() 
    addr_str = f"{address[0]}:{address[1]}" 
    print(f"\n[NEW CONNECTION] {addr_str}") 
    
    # Send Title immediately
    title_packet = cipher.encrypt(f"TITLE:{ROOM_TITLE}".encode('ascii'))
    client_sock.send(title_packet)
    
    client_data[addr_str] = client_sock 
    threading.Thread(target=handle_client, args=(client_sock, addr_str)).start() """
    
import socket
import threading
import sys
import time
from cryptography.fernet import Fernet

# --- ENCRYPTION SETUP ---
KEY = b'6u0_vT7-0X_Z6v8W-G_pX_X7Pz6J5v8B3u0_vT7-0X_=' 
cipher = Fernet(KEY)

# --- SERVER CONFIG ---
if len(sys.argv) > 1:
    IP_ADDRESS = sys.argv[1]
else:
    IP_ADDRESS = input("Enter the IP address to host: ")

ROOM_TITLE = input("Enter the Room Title: ")

while True:
    try:
        DURATION_MINS = int(input("Enter duration (Max 30 mins): "))
        if 0 < DURATION_MINS <= 30: break
        print("Please enter a number between 1 and 30.")
    except ValueError: print("Invalid input.")

EXPIRY_TIME = time.time() + (DURATION_MINS * 60)
PORT = 5555
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((IP_ADDRESS, PORT))
server.listen()

client_data = {}

def get_time_left():
    return max(0, int(EXPIRY_TIME - time.time()))

def discovery_beacon():
    beacon_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    beacon_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    while True:
        tl = get_time_left()
        msg = f"ROOM_DISCOVERY:{ROOM_TITLE}:{IP_ADDRESS}:{tl}".encode('utf-8')
        beacon_sock.sendto(msg, ('<broadcast>', 5556))
        
        if tl <= 0:
            print("\n[TIME EXPIRED] Notifying clients and shutting down...")
            # Send Final Signal to all clients
            final_msg = cipher.encrypt("SESSION_EXPIRED:TIME_OVER".encode('ascii'))
            for sock in list(client_data.values()):
                try: sock.send(final_msg)
                except: pass
            time.sleep(1)
            server.close()
            sys.exit() # Server stops here
        time.sleep(1)

def sync_timer_to_clients():
    while True:
        tl = get_time_left()
        time_packet = cipher.encrypt(f"TIME_SYNC:{tl}".encode('ascii'))
        for sock in list(client_data.values()):
            try: sock.send(time_packet)
            except: pass
        time.sleep(5)

def broadcast(message, sender_socket=None):
    for addr_str, sock in list(client_data.items()):
        if sock != sender_socket:
            try: sock.send(message)
            except: pass

def handle_client(sock, addr_str):
    try:
        init_msg = cipher.encrypt(f"TITLE_SYNC:{ROOM_TITLE}:{get_time_left()}".encode('ascii'))
        sock.send(init_msg)
        while True:
            data = sock.recv(1024)
            if not data: break
            broadcast(data, sock)
    except: pass
    if addr_str in client_data: del client_data[addr_str]

threading.Thread(target=discovery_beacon, daemon=True).start()
threading.Thread(target=sync_timer_to_clients, daemon=True).start()

print(f"Server started. Room '{ROOM_TITLE}' active.")
while True:
    try:
        client_sock, address = server.accept()
        addr_str = f"{address[0]}:{address[1]}"
        client_data[addr_str] = client_sock
        threading.Thread(target=handle_client, args=(client_sock, addr_str), daemon=True).start()
    except: break
    
    

