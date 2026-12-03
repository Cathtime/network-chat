import socket
import threading

connectedClients = {}
clients_lock = threading.Lock()

def handle_client(conn, addr):
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break 

            text = data.decode("utf-8").strip()

            with clients_lock:
                if conn not in connectedClients:
                    connectedClients[conn] = {
                        "username": text,
                        "ip": addr[0],
                        "port": addr[1]
                    }
                    print(f"[+] Registered {text} from {addr[0]}:{addr[1]}")
                    conn.sendall(f"Welcome {text}!\n".encode("utf-8"))
                else:
                    sender = connectedClients[conn]["username"]
                    msg = f"[{sender}]: {text}\n".encode("utf-8")
                    print(msg.decode("utf-8").strip())

                    for client_sock in connectedClients:
                        if client_sock is not conn:
                            client_sock.sendall(msg)
    except ConnectionResetError:
        pass
    finally:
        with clients_lock:
            user = connectedClients.pop(conn, None)
        if user:
            print(f"[-] {user['username']} disconnected")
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
