import socket
import threading
import sys
import time
from enum import Enum

class MessagingMode(Enum):
    UNICAST = 1
    BROADCAST = 2
    GROUP = 3

class ClientData:
    userName:str
    groups:list[str]
    lastTimeConnected:float
    currentMode:MessagingMode
    currentGroup:str
    currentUnicast:socket.AF_IFNET

    def __init__(self, _userName):
        self.userName = _userName
        self.lastTimeConnected = time.monotonic()
        self.groups = []
        self.currentMode = MessagingMode.BROADCAST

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

    def SendMessage(self, message, receiverAddress):
        # Need to handle when client is already disconnected
        try:
            self.serverSocket.sendto(message.encode(), receiverAddress)
        except ConnectionResetError:
            self.KickClient(receiverAddress)
        #except:
            #print("Unexpected error")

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
            message = message.decode()
            sendingUser = self.connectedClients[clientAddress]

            match message.split(' ')[0]:
                case "/exit":
                    self.KickClient(clientAddress)
                case "/connected":
                    # Heartbeat, so nothing should happen
                    continue
                case "/join":
                    group = message[6:]
                    sendingUser.groups.append(group)
                case "/leave":
                    group = message[7:]
                    if (group in sendingUser.groups):
                        sendingUser.groups.remove(group)
                case "/unicast":
                    unicastRecipient = message[9:]
                    # Make sure user exists before allowing unicast
                    for clientAddress, clientData in self.connectedClients.items():
                        if clientData.userName == unicastRecipient:
                            sendingUser.currentMode = MessagingMode.UNICAST
                            sendingUser.currentUnicast = clientAddress
                            break
                case "/broadcast":
                    sendingUser.currentMode = MessagingMode.BROADCAST
                case "/group":
                    group = message[7:]
                    if (group in sendingUser.groups):
                        sendingUser.currentMode = MessagingMode.GROUP
                        sendingUser.currentGroup = group
                case _:
                    formattedMessage = f"{sendingUser.userName}: {message}"
                    match sendingUser.currentMode:
                        case MessagingMode.UNICAST:
                            self.SendMessage(f"[{sendingUser.userName}] {formattedMessage}", sendingUser.currentUnicast)
                            continue
                        case MessagingMode.BROADCAST:
                            self.BroadcastMessage(formattedMessage)
                            continue
                        case MessagingMode.GROUP:
                            self.GroupMessage(f"[{sendingUser.currentGroup}] {formattedMessage}", sendingUser.currentGroup)
                            continue

    def BroadcastMessage(self, message):
        for clientAddress, clientData in self.connectedClients.items(): # TODO Replace with  _ if not used later on
            self.SendMessage(message, clientAddress)

    def GroupMessage(self, message, group):
        for clientAddress, clientData in self.connectedClients.items():
            if (group in clientData.groups):
                self.SendMessage(message, clientAddress)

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