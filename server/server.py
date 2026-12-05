import socket
import threading

connectedClients = {}
pendingInvites = {} 
inPrivChat = {}       

def announceToLobby(msg):
    for client_sock in connectedClients:
        if client_sock not in inPrivChat:
            client_sock.sendall(msg.encode("utf-8"))

def findClientbyUser(username):
    for client_sock, info in connectedClients.items():
        if info["username"] == username:
            return client_sock
    return None

def exitPrivChat(conn):
    partner = inPrivChat.pop(conn, None)
    if partner:
        inPrivChat.pop(partner, None)
        user_name = connectedClients[conn]["username"]
        partner_name = connectedClients[partner]["username"]
        conn.sendall(f"[Server]: You left the private chat with {partner_name}. Back in main lobby.\n".encode("utf-8"))
        partner.sendall(f"[Server]: {user_name} left the private chat. Back in main lobby.\n".encode("utf-8"))

def handle_client(conn, addr):
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode("utf-8").strip()

            if conn not in connectedClients:
                connectedClients[conn] = {"username": text, "ip": addr[0], "port": addr[1]}
                announceToLobby(f"[Server]: {text} joined the chat!\n")
                continue

            sender = connectedClients[conn]["username"]

            if text.startswith("/dm "):
                target_name = text.split(" ", 1)[1].strip()
                target_sock = findClientbyUser(target_name)

                if not target_sock or target_sock is conn:
                    conn.sendall(f"[Server]: User '{target_name}' not available.\n".encode("utf-8"))
                elif conn in inPrivChat or target_sock in inPrivChat:
                    conn.sendall("[Server]: One of you is already in a private chat.\n".encode("utf-8"))
                else:
                    pendingInvites[target_sock] = conn
                    conn.sendall(f"[Server]: Sent private chat request to {target_name}...\n".encode("utf-8"))
                    target_sock.sendall(f"[Server]: {sender} wants to start a private chat! Type /accept or /decline.\n".encode("utf-8"))

            elif text == "/accept":
                requester = pendingInvites.pop(conn, None)
                if not requester or requester not in connectedClients:
                    conn.sendall("[Server]: No valid pending invite.\n".encode("utf-8"))
                else:
                    inPrivChat[conn] = requester
                    inPrivChat[requester] = conn
                    req_name = connectedClients[requester]["username"]
                    conn.sendall(f"[Private]: Entered private chat with {req_name}. Type /back to return to lobby.\n".encode("utf-8"))
                    requester.sendall(f"[Private]: {sender} accepted! Entered private chat. Type /back to return to lobby.\n".encode("utf-8"))

            elif text == "/decline":
                requester = pendingInvites.pop(conn, None)
                if requester and requester in connectedClients:
                    requester.sendall(f"[Server]: {sender} declined your private chat request.\n".encode("utf-8"))
                conn.sendall("[Server]: Invite declined.\n".encode("utf-8"))

            elif text == "/back":
                if conn in inPrivChat:
                    exitPrivChat(conn)
                else:
                    conn.sendall("[Server]: You are already in the main lobby.\n".encode("utf-8"))

            else:
                if conn in inPrivChat:
                    partner = inPrivChat[conn]
                    partner.sendall(f"[Private - {sender}]: {text}\n".encode("utf-8"))
                else:
                    announceToLobby(f"[{sender}]: {text}\n")

    except ConnectionResetError:
        pass
    finally:
        exitPrivChat(conn)
        pendingInvites.pop(conn, None)
        user = connectedClients.pop(conn, None)
        if user:
            announceToLobby(f"[Server]: {user['username']} left the chat.\n")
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
