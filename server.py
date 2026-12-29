import socket

class Server:
    serverSocket = None

    def __init__(self, port):
        self.StartServer(port)

    # Handles binding the socket, and starts listening for connections
    def StartServer(self, serverPort):
        self.serverSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverSocket.bind(("127.0.0.1", serverPort))

        print("The server is ready")

        # Currently overloaded to also handle one client connection
        while True:
            message, clientAddress = self.serverSocket.recvfrom(1024)
            self.PrintClientDetails(clientAddress)
            modifiedMessage = message.decode().upper()
            self.serverSocket.sendto(modifiedMessage.encode(), clientAddress)

        # Under a while True so not necessary, but if needed later on
        # ServerSocket.close()

    def HandleNewClient(self, clientAddress):
        welcomeMessage = "Welcome to the server!"
        self.PrintClientDetails(clientAddress)
        self.SendClientMessage(clientAddress, welcomeMessage)

    def PrintClientDetails(self, clientAddress):
        for value in clientAddress:
            print(value)

    def SendClientMessage(self, clientAddress, message):
        self.serverSocket.sendto(message.encode(), clientAddress)
    
if __name__ == "__main__":
    server = Server(8800)