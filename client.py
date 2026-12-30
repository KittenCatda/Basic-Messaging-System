import socket
import threading
import sys

class Client():
    clientSocket = None
    serverAddress = None
    receivingMessageThread = None
    sendingMessageThread = None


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
    # Expect argv = ["client.py", username, hostname, port]
    # TODO Handle incorrect command line arguments
    client = Client(sys.argv[1], sys.argv[2], int(sys.argv[3]))
