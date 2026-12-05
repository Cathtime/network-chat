import socket
import threading
import subprocess
import sys
import os

SERVER_IP = "rmmqi-68-203-67-54.run.pinggy-free.link"
SERVER_PORT = 38415

closeConnection = False

def dmCommand(*args):
    if len(args) != 1:
        print("Usage: /dm <username>")
        return False
    return True

def quitConnection(*args):
    global closeConnection
    closeConnection = True
    return False

def passThrough(*args):
    return True

commands = {
    "dm": dmCommand,
    "accept": passThrough,
    "decline": passThrough,
    "back": passThrough,
    "quit": quitConnection,
}

def processText(client_sock):
    while not closeConnection:
        text = input("You: ").strip()
        if not text:
            continue

        if text.startswith("/"):
            msg = text.split()
            cmdName = msg[0].removeprefix("/").lower()
            args = msg[1:]

            if cmdName in commands:
                should_send = commands[cmdName](*args)
                if should_send:
                    client_sock.sendall(text.encode("utf-8"))
            else:
                print("Unknown command")
        else:
            client_sock.sendall(text.encode("utf-8"))

def receive_messages(sock):
    try:
        while True:
            data = sock.recv(1024)
            if not data:
                print("\n[Disconnected from server]")
                os._exit(0)

            message = data.decode("utf-8").strip()
            print(f"\r\033[K{message}\nYou: ", end="", flush=True)
    except (ConnectionResetError, OSError):
        print("\n[Connection lost]")
        os._exit(0)

client_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    client_sock.connect((SERVER_IP, SERVER_PORT))
except ConnectionRefusedError:
    print(f"Could not connect to {SERVER_IP}:{SERVER_PORT}. Is the server running?")
    sys.exit(1)

username = input("Enter your username: ").strip()
while not username:
    username = input("Username cannot be empty. Enter your username: ").strip()

client_sock.sendall(username.encode("utf-8"))

recv_thread = threading.Thread(target=receive_messages, args=(client_sock,), daemon=True)
recv_thread.start()

print("Connected! Commands: /dm <user>, /accept, /decline, /back, /quit")

try:
    processText(client_sock)
except KeyboardInterrupt:
    pass
finally:
    client_sock.close()
    print("\nExited chat.")
