from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import os
import sys

app = Flask(__name__)
CORS(app) # Allows React to talk to this API

@app.route('/create-room', methods=['POST'])
def create_room():
    data = request.json
    # Launch server.py in a new terminal so admin console works
    cmd = f'echo -e "{data["title"]}\\n{data["duration"]}" | python3 server.py {data["ip"]}; exec bash'
    subprocess.Popen(['gnome-terminal', '--', 'bash', '-c', cmd])
    return jsonify({"status": "Server Started"})

@app.route('/join-room', methods=['POST'])
def join_room():
    data = request.json
    # Launch client.py and pass nickname
    cmd = f'echo "{data["nickname"]}" | python3 client.py {data["ip"]}'
    subprocess.Popen(['bash', '-c', cmd])
    return jsonify({"status": "Client Started"})

@app.route('/discover', methods=['GET'])
def discover():
    subprocess.Popen([sys.executable, "discovery.py"])
    return jsonify({"status": "Discovery Opened"})

if __name__ == '__main__':
    app.run(port=5000)
