import socket
import threading

connectedClients = {}
clients_lock = threading.Lock()

def announceToClients(msg):
    for client_sock in connectedClients:
        client_sock.sendall(msg.encode("utf-8"))

def handle_client(conn, addr):
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode("utf-8").strip()

            if conn not in connectedClients:
                connectedClients[conn] = {"username": text, "ip": addr[0], "port": addr[1]}
                announceToClients(f"[Server]: {text} joined the chat!\n")
            else:
                sender = connectedClients[conn]["username"]
                announceToClients(f"[{sender}]: {text}\n")
    except ConnectionResetError:
        pass
    finally:
        user = connectedClients.pop(conn, None)
        if user:
            announceToClients(f"[Server]: {user['username']} left the chat.\n")
        conn.close()

serversocket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
serversocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
serversocket.bind(("0.0.0.0", 5000))
serversocket.listen()

print("Server listening on port 5000...")

while True:
    conn, addr = serversocket.accept()
    thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True) 
    thread.start()
