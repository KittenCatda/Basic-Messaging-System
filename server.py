import socket
import threading
import sys
import time

class ClientData:
    userName:str
    groups:list[str]
    lastTimeConnected:float

    def __init__(self, _userName):
        self.userName = _userName
        self.lastTimeConnected = time.monotonic()

class Server:
    serverSocket = None
    # Dictionary from address to the data about the client, e.g. username and groups
    connectedClients:dict[tuple[str,int], ClientData]
    connectingClientsThread:threading.Thread
    timeoutProbeThread:threading.Thread
    clientTimeout = 15

    def __init__(self, port:int):
        self.StartServer(port)
        self.connectingClientsThread = threading.Thread(target=self.ListenToClients)
        self.connectingClientsThread.start()
        self.timeoutProbeThread = threading.Thread(target=self.ProbeForTimeouts)
        self.timeoutProbeThread.start()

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
                if (message.decode().startswith("/connect ")):
                    userName = message.decode()[9:]
                    self.HandleNewClient(userName, clientAddress)
                continue

            # Unneeded behaviour, but allows for testing.
            self.connectedClients[clientAddress].lastTimeConnected = time.monotonic()
            modifiedMessage = message.decode()
            sendingUser = self.connectedClients[clientAddress].userName

            match modifiedMessage.split(' ')[0]:
                case "/exit":
                    self.KickClient(clientAddress)
                case "/connected":
                    continue
                case "/join":
                    continue
                case "/leave":
                    continue
                case "/unicast":
                    continue
                case "/broadcast":
                    continue
                case "/group":
                    continue
                case _:
                    self.BroadcastMessage(f"{sendingUser}: {modifiedMessage}")
                    continue

    # A None sender address refers to a server message (for now)
    def BroadcastMessage(self, message, senderAddress=None, group=None):
        for clientAddress, clientData in self.connectedClients.items():
            # Revisit once groups have been implemented
            if (group == None or group in clientData.groups):
                try:
                    self.SendMessage(message, clientAddress, senderAddress)
                except ConnectionResetError:
                    self.KickClient(clientAddress)
                    continue
                except:
                    print("Unexpected error")
                    sys.exit()

    def KickClient(self, clientAddress):
        userName = self.connectedClients[clientAddress].userName
        self.connectedClients.pop(clientAddress)
        self.BroadcastMessage(f"{userName} has left")

    def ProbeForTimeouts(self):
        while True:
            time.sleep(1)
            kickClients = []
            for clientAddress, clientData in self.connectedClients.items():
                if time.monotonic() - clientData.lastTimeConnected > self.clientTimeout:
                    kickClients.append(clientAddress)
            for address in kickClients:
                self.KickClient(address)
    
if __name__ == "__main__":
    # Expect argv = ["server.py", port]
    # TODO handle incorrect arguments
    server = Server(int(sys.argv[1]))