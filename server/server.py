import socket

# use the conn/addr variables to keep track of clients
connectedClients = {}

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as serversocket:
    serversocket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    serversocket.bind(("127.0.0.1", 5000))
    serversocket.listen()

    conn, addr = serversocket.accept()
    with conn:
        data = conn.recv(1024)
        if data:
            print(data.decode("utf-8"))
            conn.sendall("fuck u too".encode("utf-8"))