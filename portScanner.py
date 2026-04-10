import termcolor
import socket
import threading
from queue import Queue

"""
Function designed to scan a range of ports on a specified target IP address.
Its a for each loop that iterates through a range of ports.
Now optimized with threading for parallel scanning.
"""
def scan(targets, ports, num_threads=50):
    queue = Queue()
    
    # Fill queue with port numbers
    for port in range(1, ports + 1):
        queue.put(port)
    
    # Worker function for threads
    def worker():
        while True:
            port = queue.get()
            if port is None:
                break
            scan_port(targets, port)
            queue.task_done()
    
    # Create and start threads
    threads = []
    for _ in range(num_threads):
        t = threading.Thread(target=worker, daemon=True)
        t.start()
        threads.append(t)
    
    # Wait for queue to be processed
    queue.join()
    
    # Signal threads to exit
    for _ in range(num_threads):
        queue.put(None)
    
    for t in threads:
        t.join()

"""
Function aimed to scan a specific port on a given IP address. 
It attempts to establish a connection to the specified port and prints whether the port is open or closed 
based on the success of the connection attempt. 
"""
def scan_port(ipaddress, port, timeout=1):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ipaddress, port))
        if result == 0:
            print(termcolor.colored(f"[+] Port {port} is open", "green"))
        sock.close()
    except socket.gaierror:
        print(termcolor.colored("[!] Error: Hostname could not be resolved", "yellow"))
    except socket.error:
        print(termcolor.colored("[!] Connection error", "yellow"))

targets = input("[* ]Enter the target IP address to scan(splitted by commas): ")
ports = int(input("[*] Enter the number of ports to scan: "))

if ',' in targets:
    for ipaddress in targets.split(','):
        print(f"\n[*] Scanning {ipaddress.strip()}...")
        scan(ipaddress.strip(), ports)
else:
    print(f"\n[*] Scanning {targets}...")
    scan(targets, ports)