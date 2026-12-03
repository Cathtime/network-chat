import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as clientsocket:
    clientsocket.connect(("127.0.0.1", 5000))

    message = input("Send: ")
    clientsocket.sendall(message.encode("utf-8"))

    data = clientsocket.recv(1024)
    if data:
        print(data.decode("utf-8"))