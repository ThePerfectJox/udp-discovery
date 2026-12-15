"""Run on the device you want to find. Stop with Ctrl+C."""
import socket
from datetime import datetime
 
PORT = 50000
 
 
def log(phase, message):
    print(f"{datetime.now():%H:%M:%S} [{phase}] {message}", flush=True)
 
 
name = socket.gethostname()
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
 
log("1/4 START", f"Opening UDP port {PORT} on {name}")
try:
    s.bind(("", PORT))
except OSError as e:
    log("FAILED", f"Can't open port {PORT}: {e}")
    log("FAILED", "Is another responder already running?")
    raise SystemExit(1)
 
s.settimeout(1)  # wake up every second so Ctrl+C works on Windows
log("2/4 WAITING", "Ready. Waiting for a DISCOVER message...")
 
try:
    while True:
        try:
            data, addr = s.recvfrom(1024)
        except (socket.timeout, ConnectionResetError):
            continue
 
        log("3/4 RECEIVED", f"{data!r} from {addr[0]}:{addr[1]}")
        if data != b"DISCOVER":
            log("IGNORED", "Not a DISCOVER message")
            continue
 
        try:
            s.sendto(name.encode(), addr)
            log("4/4 REPLIED", f"Sent '{name}' to {addr[0]}:{addr[1]}")
        except OSError as e:
            log("FAILED", f"Couldn't send the reply: {e}")
except KeyboardInterrupt:
    log("STOPPED", "Responder closed")
finally:
    s.close()