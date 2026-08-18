#!/usr/bin/env python3
"""
NMAP REPLICA - Simple Network Scanner
A Python-based network scanner with Nmap-like functionality
"""

import socket
import threading
import time
import sys
import argparse
from datetime import datetime

class NmapReplica:
    """Main scanner class"""
    
    def __init__(self, target, verbose=False):
        self.target = target
        self.verbose = verbose
        self.open_ports = []
        self.ip = None
        self.services = {}
        
        # Common services
        self.common_ports = {
            20: 'FTP-data', 21: 'FTP', 22: 'SSH', 23: 'Telnet',
            25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3',
            111: 'RPC', 135: 'MSRPC', 139: 'NetBIOS', 143: 'IMAP',
            443: 'HTTPS', 445: 'SMB', 993: 'IMAPS', 995: 'POP3S',
            3306: 'MySQL', 3389: 'RDP', 5432: 'PostgreSQL',
            5900: 'VNC', 6379: 'Redis', 8080: 'HTTP-Alt'
        }
    
    def log(self, message):
        """Print log message if verbose"""
        if self.verbose:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def resolve_target(self):
        """Resolve hostname to IP"""
        try:
            self.ip = socket.gethostbyname(self.target)
            self.log(f"Resolved {self.target} -> {self.ip}")
            return True
        except:
            self.log(f"Failed to resolve {self.target}")
            return False
    
    def scan_port(self, port):
        """Scan a single port"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((self.ip, port))
            sock.close()
            
            if result == 0:
                # Try to get service banner
                service = self.grab_banner(port)
                self.services[port] = service
                return True
            return False
        except:
            return False
    
    def grab_banner(self, port):
        """Try to grab service banner"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((self.ip, port))
            
            # Send a probe for HTTP
            if port in [80, 443, 8080, 8443]:
                sock.send(b'HEAD / HTTP/1.0\r\n\r\n')
            elif port == 21:  # FTP
                pass
            elif port == 22:  # SSH
                pass
            elif port == 25:  # SMTP
                sock.send(b'EHLO test\r\n')
            
            banner = sock.recv(1024)
            sock.close()
            
            # Identify service from banner
            banner_str = banner.decode('utf-8', errors='ignore')
            if 'SSH' in banner_str:
                return 'SSH'
            elif 'HTTP' in banner_str:
                return 'HTTP'
            elif '220' in banner_str and 'FTP' in banner_str:
                return 'FTP'
            elif '+OK' in banner_str:
                return 'POP3'
            elif 'MySQL' in banner_str:
                return 'MySQL'
            
            # Fallback to common port mapping
            return self.common_ports.get(port, 'unknown')
            
        except:
            return self.common_ports.get(port, 'unknown')
    
    def scan_ports(self, port_range, threads=50):
        """Scan multiple ports with threading"""
        # Parse port range
        ports = []
        if '-' in port_range:
            start, end = map(int, port_range.split('-'))
            ports = list(range(start, min(end + 1, 65536)))
        else:
            ports = [int(p) for p in port_range.split(',')]
        
        self.log(f"Scanning {len(ports)} ports with {threads} threads")
        
        def worker(port):
            if self.scan_port(port):
                self.open_ports.append(port)
                service = self.services.get(port, 'unknown')
                self.log(f"  Port {port}: OPEN - {service}")
        
        # Thread pool
        thread_pool = []
        for port in ports:
            thread = threading.Thread(target=worker, args=(port,))
            thread.daemon = True
            thread.start()
            thread_pool.append(thread)
            
            if len(thread_pool) >= threads:
                for t in thread_pool:
                    t.join()
                thread_pool = []
        
        for thread in thread_pool:
            thread.join()
    
    def display_results(self):
        """Display scan results"""
        print("\n" + "="*60)
        print(f"SCAN RESULTS FOR {self.target} ({self.ip})")
        print("="*60)
        
        if self.open_ports:
            print(f"\nOpen Ports: {len(self.open_ports)}")
            print("-" * 40)
            print("PORT     SERVICE")
            print("-" * 40)
            for port in sorted(self.open_ports):
                service = self.services.get(port, 'unknown')
                print(f"{port:<8} {service}")
        else:
            print("\nNo open ports found")
            print("Tips:")
            print("  - Try scanning more ports: -p 1-1000")
            print("  - Try a different target: scanme.nmap.org")
            print("  - Make sure the target is reachable")
        
        print("="*60)
    
    def run(self, port_range="1-1000", threads=50):
        """Main execution"""
        print(f"\n[*] Scanning target: {self.target}")
        print(f"[*] Port range: {port_range}")
        
        if not self.resolve_target():
            return
        
        start_time = time.time()
        self.scan_ports(port_range, threads)
        elapsed = time.time() - start_time
        
        self.display_results()
        print(f"Scan completed in {elapsed:.2f} seconds")

def main():
    """Command line interface"""
    parser = argparse.ArgumentParser(
        description='Python Nmap Replica - Network Scanner',
        epilog='Examples:\n  python3 nmap_replica.py 127.0.0.1 -p 1-100\n  python3 nmap_replica.py scanme.nmap.org -p 22,80,443 -v'
    )
    
    parser.add_argument('target', help='Target IP or hostname')
    parser.add_argument('-p', '--ports', default='1-100', 
                        help='Port range (e.g., 1-1000 or 22,80,443)')
    parser.add_argument('-t', '--threads', type=int, default=50,
                        help='Number of threads (default: 50)')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='Verbose output')
    
    args = parser.parse_args()
    
    scanner = NmapReplica(args.target, args.verbose)
    scanner.run(args.ports, args.threads)

if __name__ == "__main__":
    main()
