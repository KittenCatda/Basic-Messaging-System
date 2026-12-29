import socket
import threading

class Client():
    clientSocket = None
    serverAddress = None
    serverMessageThread = None

    def __init__(self, userName, hostName, port):
        self.StartClient(userName, hostName, port)
        self.serverMessagesThread = threading.Thread(target=self.ListenForMessagesFromServer())
        self.serverMessagesThread.start()

    def StartClient(self, userName, serverName, serverPort):
        self.clientSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.serverAddress = (serverName, serverPort)

    def SendMessage(self, message):
        self.clientSocket.sendto(message.encode(), self.serverAddress)

    def ReceiveMessage(self):
        receivedMessage, address = self.clientSocket.recvfrom(1024)

        return receivedMessage.decode(), address

    def ListenForMessagesFromServer(self):
        while True:
            message, address = self.ReceiveMessage()
            if (address == self.serverAddress):
                print(message)

if __name__ == "__main__":
    client = Client(userName = "John", hostName = "127.0.0.1", port = 8800)
