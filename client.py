import socket
import threading
import sys
import time

# For now, shall use / commands, hopefully add ui later on.

class Client():
    clientSocket = None
    serverAddress = None
    receivingMessageThread:threading.Thread
    sendingMessageThread:threading.Thread
    maintainConnectionThread:threading.Thread
    heartbeatPeriod = 5

    clientExit = threading.Event()

    def __init__(self, userName:str, hostName:str, port:int):
        self.StartClient(userName, hostName, port)
        self.receivingMessageThread = threading.Thread(target=self.ListenForMessagesFromServer)
        self.sendingMessageThread = threading.Thread(target=self.EnterMessagesToSend)
        self.maintainConnectionThread = threading.Thread(target=self.MaintainConnection)
        self.receivingMessageThread.start()
        self.sendingMessageThread.start()
        self.maintainConnectionThread.start()

    def StartClient(self, userName, serverName, serverPort):
        self.clientSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverAddress = (serverName, serverPort)
        self.clientSocket.bind(("127.0.0.1", 0))
        self.clientSocket.settimeout(1.0)
        self.SendMessage(f"/connect {userName}")

    def SendMessage(self, message):
        self.clientSocket.sendto(message.encode(), self.serverAddress)

    def ReceiveMessage(self):
        receivedMessage, address = self.clientSocket.recvfrom(1024)

        return receivedMessage.decode(), address

    def ListenForMessagesFromServer(self):
        while not self.clientExit.is_set():
            try:
                message, address = self.ReceiveMessage()
                if (address == self.serverAddress):
                    print(message)

            except socket.timeout:
                continue
            
            except OSError:
                if not self.clientExit.is_set():
                    self.clientExit.set()
                break

    def EnterMessagesToSend(self):
        while not self.clientExit.is_set():
            message = input()

            match message:
                case "/exit":
                    self.ExitServer()
                case _:
                    self.SendMessage(message)

    def ExitServer(self):
        self.SendMessage("/exit")
        self.clientExit.set()

    def MaintainConnection(self):
        lastHeartbeat = time.monotonic()

        while not self.clientExit.is_set():
            if (time.monotonic() - lastHeartbeat >= self.heartbeatPeriod):
                self.SendMessage("/connected")
                lastHeartbeat = time.monotonic()

if __name__ == "__main__":
    # Expect argv = ["client.py", username, hostname, port]
    # TODO Handle incorrect command line arguments
    client = Client(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    
    sys.exit()
