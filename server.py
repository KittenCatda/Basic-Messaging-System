import socket

def start_server():
    serverPort = 8800
    serverSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    serverSocket.bind(("127.0.0.1", serverPort))
    
    print("The server is ready")
    while True:
        message, clientAddress = serverSocket.recvfrom(1024)
        modifiedMessage = message.decode().upper()
        serverSocket.sendto(modifiedMessage.encode(), clientAddress)

    serverSocket.close()

if __name__ == "__main__":
    start_server()