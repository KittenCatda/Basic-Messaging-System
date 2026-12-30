import socket
import threading
import sys

class ClientData:
    userName:str
    groups:list[str]

    def __init__(self, _userName):
        self.userName = _userName

class Server:
    serverSocket = None
    # Dictionary from address to the data about the client, e.g. username and groups
    connectedClients = None
    connectingClientsThread = None

    def __init__(self, port:int):
        self.StartServer(port)
        self.connectingClientsThread = threading.Thread(target=self.ListenToClients)
        self.connectingClientsThread.start()

    # Handles binding the socket, and starts listening for connections
    def StartServer(self, serverPort):
        self.serverSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverSocket.bind(("127.0.0.1", serverPort))

        self.connectedClients = {}

        print("The server is ready")

    def HandleNewClient(self, userName, clientAddress):
        newClient = ClientData(userName)
        self.connectedClients.update({clientAddress: newClient})
        welcomeMessage = "Welcome to the server!"
        self.PrintClientDetails(clientAddress)
        self.SendMessage(welcomeMessage, clientAddress)
        joinMessage = f"{userName} has joined"
        self.BroadcastMessage(joinMessage)

    def PrintClientDetails(self, clientAddress):
        for value in clientAddress:
            print(value)

    def SendMessage(self, message, receiverAddress, senderAddress=None):
        self.serverSocket.sendto(message.encode(), receiverAddress)

    def ListenToClients(self):
        while True:
            message, clientAddress = self.serverSocket.recvfrom(1024)
            # print("message received")
            if (clientAddress not in self.connectedClients.keys()):
                self.HandleNewClient(message.decode(), clientAddress)
                continue

            # Unneeded behaviour, but allows for testing.
            modifiedMessage = message.decode()

            match modifiedMessage:
                case "/exit":
                    self.KickClient(clientAddress)
                case _:
                    self.serverSocket.sendto(modifiedMessage.encode(), clientAddress)

    # A None sender address refers to a server message (for now)
    def BroadcastMessage(self, message, senderAddress=None, group=None):
        for clientAddress, clientData in self.connectedClients.items():
            # Revisit once groups have been implemented
            if (group == None or group in clientData.groups):
                self.SendMessage(message, clientAddress, senderAddress)

    def KickClient(self, clientAddress):
        userName = self.connectedClients[clientAddress].userName
        self.connectedClients.pop(clientAddress)
        self.BroadcastMessage(f"{userName} has left")
    
if __name__ == "__main__":
    # Expect argv = ["server.py", port]
    # TODO handle incorrect arguments
    server = Server(int(sys.argv[1]))