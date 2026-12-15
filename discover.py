"""Find devices that are running responder.py.
 
python discover.py                  broadcast to the whole subnet
python discover.py 10.244.120.252   send to one device only (direct test)
"""
import ipaddress
import socket
import sys
import time
from datetime import datetime
 
PORT = 50000
SUBNET_MASK = "255.255.240.0"  # from ipconfig, on the adapter you're using
ATTEMPTS = 3                   # Wi-Fi can drop a broadcast, so send a few
WAIT_SECONDS = 2               # how long to listen after each attempt
 
 
def log(phase, message):
    print(f"{datetime.now():%H:%M:%S} [{phase}] {message}", flush=True)
 
 
def get_my_ip():
    # Connecting a UDP socket sends nothing; it only picks the active adapter
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        probe.connect(("8.8.8.8", 80))
        return probe.getsockname()[0]
 
 
# Phase 1: work out where to send
try:
    my_ip = get_my_ip()
except OSError as e:
    log("FAILED", f"No network connection: {e}")
    raise SystemExit(1)
 
if len(sys.argv) > 1:
    mode, target = "DIRECT", sys.argv[1]
else:
    network = ipaddress.ip_network(f"{my_ip}/{SUBNET_MASK}", strict=False)
    mode, target = "BROADCAST", str(network.broadcast_address)
log("1/4 SETUP", f"My IP: {my_ip} | Mode: {mode} | Target: {target}:{PORT}")
 
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
 
found = {}
refused = False
 
for attempt in range(1, ATTEMPTS + 1):
    # Phase 2: send
    try:
        s.sendto(b"DISCOVER", (target, PORT))
    except OSError as e:
        log("FAILED", f"Couldn't send: {e}")
        raise SystemExit(1)
    log("2/4 SENT", f"DISCOVER, attempt {attempt}/{ATTEMPTS}")
 
    # Phase 3: listen for replies
    log("3/4 LISTENING", f"Waiting {WAIT_SECONDS}s for replies...")
    deadline = time.monotonic() + WAIT_SECONDS
    while (remaining := deadline - time.monotonic()) > 0:
        s.settimeout(remaining)
        try:
            data, addr = s.recvfrom(1024)
        except socket.timeout:
            break
        except ConnectionResetError:
            refused = True
            continue
        if addr[0] not in found:
            found[addr[0]] = data.decode(errors="replace")
            log("3/4 REPLY", f"{found[addr[0]]} -> {addr[0]}")
 
s.close()
 
# Phase 4: result
if found:
    log("4/4 RESULT", f"SUCCESS: found {len(found)} device(s)")
    for ip, name in found.items():
        print(f"    {name} -> {ip}")
else:
    log("4/4 RESULT", "NOTHING FOUND: no replies")
    if refused:
        print("    The target was reached, but nothing is listening on that port.")
        print("    Start responder.py on it.")
    else:
        print("    Check the responder's window:")
        print("    - It shows RECEIVED: this machine's firewall is dropping the reply.")
        print("    - It shows nothing:  the request never reached it.")
        if mode == "BROADCAST":
            print("      Next, try: python discover.py <responder IP>")
        else:
            print("      Check for a Python Block rule in the responder's firewall.")
    raise SystemExit(1)
 