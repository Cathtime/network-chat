import socket
import threading
import sys
import os

SERVER_IP = "127.0.0.1" 
SERVER_PORT = 5000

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

def main():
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

    print("Connected! Type a message and press Enter (or type /quit to exit).")

    try:
        while True:
            text = input("You: ").strip()
            if not text:
                continue
            if text.lower() == "/quit":
                break
            client_sock.sendall(text.encode("utf-8"))
    except KeyboardInterrupt:
        pass
    finally:
        client_sock.close()
        print("\nExited chat.")

if __name__ == "__main__":
    main()
