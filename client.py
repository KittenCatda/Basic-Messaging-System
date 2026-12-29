import socket
import threading

class Client():
    clientSocket = None
    serverAddress = None
    receivingMessageThread = None
    sendingMessageThread = None


    def __init__(self, userName, hostName, port):
        self.StartClient(userName, hostName, port)
        self.receivingMessageThread = threading.Thread(target=self.ListenForMessagesFromServer)
        self.sendingMessageThread = threading.Thread(target=self.EnterMessagesToSend)
        self.receivingMessageThread.start()
        self.sendingMessageThread.start()

    def StartClient(self, userName, serverName, serverPort):
        self.clientSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.clientSocket.bind(("127.0.0.1", 8000))
        self.serverAddress = (serverName, serverPort)
        self.SendMessage(userName)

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

    def EnterMessagesToSend(self):
        while True:
            message = input("Enter your message: ")
            # Here we will parse this message to check if the user wants to do smth else
            self.SendMessage(message)

if __name__ == "__main__":
    client = Client(userName = "John", hostName = "127.0.0.1", port = 8800)
