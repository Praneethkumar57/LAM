"""import socket
import threading
import sys
import tkinter as tk
from tkinter import scrolledtext
from cryptography.fernet import Fernet

KEY = b'6u0_vT7-0X_Z6v8W-G_pX_X7Pz6J5v8B3u0_vT7-0X_=' 
cipher = Fernet(KEY)

if len(sys.argv) > 1:
    SERVER_IP = sys.argv[1] #
else:
    SERVER_IP = input("Enter Server IP: ") #

PORT = 5555 #
nickname = input("Choose a nickname: ") #

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM) #
try:
    client.connect((SERVER_IP, PORT)) #
except Exception as e:
    print(f"Connection error: {e}")
    sys.exit()

class ChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Connecting to {SERVER_IP}...") # Default title

        self.display = scrolledtext.ScrolledText(root, state='disabled')
        self.display.pack(padx=10, pady=10)

        self.entry = tk.Entry(root)
        self.entry.pack(padx=10, pady=10, fill="x")
        self.entry.bind("<Return>", self.send)

        threading.Thread(target=self.receive, daemon=True).start() #

    def update_chat(self, message):
        self.display.config(state='normal')
        self.display.insert(tk.END, message + "\n")
        self.display.yview(tk.END)
        self.display.config(state='disabled')

    def receive(self):
        while True:
            try:
                encrypted_msg = client.recv(1024) #
                if not encrypted_msg: break
                
                message = cipher.decrypt(encrypted_msg).decode('ascii')
                
                # Check if this is the special Room Title message
                if message.startswith("TITLE:"):
                    room_name = message.replace("TITLE:", "")
                    self.root.title(f"Room: {room_name} | User: {nickname}")
                else:
                    self.update_chat(message)
            except:
                print("An error occurred!") #
                client.close() #
                break

    def send(self, event=None):
        msg = self.entry.get()
        if msg:
            full_message = f'{nickname}: {msg}' #
            self.update_chat(full_message)
            encrypted_message = cipher.encrypt(full_message.encode('ascii'))
            client.send(encrypted_message)
            self.entry.delete(0, tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatApp(root)
    root.mainloop() """
    

import socket
import threading
import sys
import tkinter as tk
from tkinter import scrolledtext, messagebox
from cryptography.fernet import Fernet

KEY = b'6u0_vT7-0X_Z6v8W-G_pX_X7Pz6J5v8B3u0_vT7-0X_=' 
cipher = Fernet(KEY)

if len(sys.argv) > 1: SERVER_IP = sys.argv[1]
else: SERVER_IP = input("Enter Server IP: ")
nickname = input("Choose a nickname: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((SERVER_IP, 5555))

class ChatGUI:
    def __init__(self, root):
        self.root = root
        self.room_name = "Connecting..."
        
        # Chat Display
        self.txt = scrolledtext.ScrolledText(root, state='disabled')
        self.txt.pack(padx=10, pady=10)
        
        # Input Frame
        self.controls_frame = tk.Frame(root)
        self.controls_frame.pack(padx=10, pady=10, fill='x')
        
        self.entry = tk.Entry(self.controls_frame)
        self.entry.pack(side=tk.LEFT, fill='x', expand=True)
        self.entry.bind("<Return>", self.send)
        
        threading.Thread(target=self.receive, daemon=True).start()

    def handle_session_end(self):
        """Displays 'Time Over' and provides an Exit button."""
        # Disable entry
        self.entry.destroy()
        
        # Add Exit Button
        exit_btn = tk.Button(self.controls_frame, text="TIME OVER - CLICK TO EXIT", 
                             bg="red", fg="white", command=self.root.destroy)
        exit_btn.pack(fill='x', expand=True)
        
        messagebox.showwarning("Session Ended", "The room timer has expired. This session is now closed.")

    def receive(self):
        while True:
            try:
                data = client.recv(1024)
                if not data: break
                msg = cipher.decrypt(data).decode('ascii')
                
                if "SESSION_EXPIRED" in msg:
                    self.handle_session_end()
                    break
                elif msg.startswith("TITLE_SYNC:"):
                    self.room_name = msg.split(":")[1]
                elif msg.startswith("TIME_SYNC:"):
                    tl = int(msg.split(":")[1])
                    m, s = divmod(tl, 60)
                    self.root.title(f"[{m:02d}:{s:02d}] Room: {self.room_name}")
                else:
                    self.txt.config(state='normal')
                    self.txt.insert(tk.END, msg + "\n")
                    self.txt.config(state='disabled')
                    self.txt.yview(tk.END)
            except: break
        client.close()

    def send(self, event=None):
        raw_msg = self.entry.get()
        if raw_msg:
            msg = f"{nickname}: {raw_msg}"
            self.txt.config(state='normal')
            self.txt.insert(tk.END, msg + "\n")
            self.txt.config(state='disabled')
            self.txt.yview(tk.END)
            try:
                client.send(cipher.encrypt(msg.encode('ascii')))
                self.entry.delete(0, tk.END)
            except: pass

root = tk.Tk()
gui = ChatGUI(root)
root.mainloop()
