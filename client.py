import socket
import threading
import sys

# For now, shall use / commands, hopefully add ui later on.

class Client():
    clientSocket = None
    serverAddress = None
    receivingMessageThread = None
    sendingMessageThread = None

    clientExit = threading.Event()

    def __init__(self, userName:str, hostName:str, port:int):
        self.StartClient(userName, hostName, port)
        self.receivingMessageThread = threading.Thread(target=self.ListenForMessagesFromServer)
        self.sendingMessageThread = threading.Thread(target=self.EnterMessagesToSend)
        self.receivingMessageThread.start()
        self.sendingMessageThread.start()

    def StartClient(self, userName, serverName, serverPort):
        self.clientSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverAddress = (serverName, serverPort)
        self.clientSocket.bind(("127.0.0.1", 0))
        self.clientSocket.settimeout(1.0)
        self.SendMessage(userName)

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
            message = input("Enter your message: ")

            match message:
                case "/exit":
                    self.ExitServer()
                case _:
                    self.SendMessage(message)

    def ExitServer(self):
        self.SendMessage("/exit")
        self.clientExit.set()

if __name__ == "__main__":
    # Expect argv = ["client.py", username, hostname, port]
    # TODO Handle incorrect command line arguments
    client = Client(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    
    sys.exit()
