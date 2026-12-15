import socket
 
PORT = 50000
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("", PORT))
 
while True:
    try:
        data, addr = s.recvfrom(1024)
        if data == b"DISCOVER":
            s.sendto(socket.gethostname().encode(), addr)
    except ConnectionResetError:
        pass