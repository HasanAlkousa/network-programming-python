from socket import *

serverName = "www.ingonline.nu"
serverPort = 80
board = "xoxoeoeex"

clientSocket = socket(AF_INET, SOCK_STREAM)
clientSocket.connect((serverName, serverPort))

httpRequest = (
    "GET /tictactoe/index.php?board=" + board + " HTTP/1.1\r\n"
    "Host: www.ingonline.nu\r\n"
    "Connection: close\r\n"
    "\r\n"
)

clientSocket.send(httpRequest.encode())
print("=== HTTP REQUEST SKICKAD ===")
print(httpRequest)

print("=== HTTP RESPONSE FRAN SERVERN ===")
response = b""
while True:
    data = clientSocket.recv(4096)
    if not data:
        break
    response += data

print(response.decode())
clientSocket.close()
