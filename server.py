import socket
import threading

class Server:
    serverSocket = None
    # Dictionary from address to the data about the client, e.g. username and groups
    connectedClients = None
    connectingClientsThread = None

    def __init__(self, port):
        self.StartServer(port)
        self.connectingClientsThread = threading.Thread(target=self.ListenToClients)
        self.connectingClientsThread.start()

    # Handles binding the socket, and starts listening for connections
    def StartServer(self, serverPort):
        self.serverSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverSocket.bind(("127.0.0.1", serverPort))

        self.connectedClients = {}

        print("The server is ready")

    def HandleNewClient(self, clientAddress):
        self.connectedClients[clientAddress] = []
        welcomeMessage = "Welcome to the server!"
        self.PrintClientDetails(clientAddress)
        self.SendMessage(welcomeMessage, clientAddress)

    def PrintClientDetails(self, clientAddress):
        for value in clientAddress:
            print(value)

    def SendMessage(self, message, receiverAddress, senderAddress=None):
        self.serverSocket.sendto(message.encode(), receiverAddress)

    def ListenToClients(self):
        while True:
            message, clientAddress = self.serverSocket.recvfrom(1024)
            if (clientAddress not in self.connectedClients.keys()):
                self.HandleNewClient(clientAddress)

            # Unneeded behaviour, but allows for testing.
            modifiedMessage = message.decode().upper()
            self.serverSocket.sendto(modifiedMessage.encode(), clientAddress)

    def BroadcastMessage(self, message, senderAddress, group=None):
        for clientAddress, clientData in self.connectedClients:
            # Revisit once groups have been implemented
            if (group == None or group in clientData[0]):
                self.SendMessage(message, clientAddress, senderAddress)

    
if __name__ == "__main__":
    server = Server(8800)