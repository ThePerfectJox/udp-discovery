import socket
 
BROADCAST = "10.244.117.255"
PORT = 50000
 
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
s.settimeout(3)
s.sendto(b"DISCOVER", (BROADCAST, PORT))
 
try:
    while True:
        data, addr = s.recvfrom(1024)
        print(f"{data.decode()} -> {addr[0]}")
except socket.timeout:
    print("Done")