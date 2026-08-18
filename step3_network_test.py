#!/usr/bin/env python3
"""
Step 3: Test Your Network Connection
Simple network connectivity test - NO COMMAND LINE ARGUMENTS NEEDED
"""

import socket
import subprocess
import sys

def test_dns():
    """Test DNS resolution"""
    print("\n[TEST 1] DNS Resolution Test")
    print("-" * 40)
    
    try:
        ip = socket.gethostbyname("google.com")
        print(f"✓ SUCCESS: google.com → {ip}")
        return True
    except socket.gaierror:
        print("✗ FAILED: Cannot resolve google.com")
        print("  Check your internet connection")
        return False

def test_ping():
    """Test ICMP ping"""
    print("\n[TEST 2] ICMP Ping Test")
    print("-" * 40)
    
    try:
        result = subprocess.run(
            ['ping', '-c', '1', '-W', '2', '8.8.8.8'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        if result.returncode == 0:
            print("✓ SUCCESS: Can reach 8.8.8.8")
            return True
        else:
            print("✗ FAILED: Cannot ping 8.8.8.8")
            print("  This may be normal if ICMP is blocked")
            return False
    except FileNotFoundError:
        print("✗ FAILED: 'ping' command not found")
        return False

def test_port():
    """Test TCP port connectivity"""
    print("\n[TEST 3] TCP Port Test")
    print("-" * 40)
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(("google.com", 80))
        sock.close()
        
        if result == 0:
            print("✓ SUCCESS: Can connect to google.com:80")
            return True
        else:
            print(f"✗ FAILED: Cannot connect to google.com:80 (Error: {result})")
            return False
    except Exception as e:
        print(f"✗ FAILED: Error - {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("NETWORK CONNECTION TEST")
    print("=" * 60)
    
    results = []
    
    # Run all tests
    results.append(("DNS Resolution", test_dns()))
    results.append(("ICMP Ping", test_ping()))
    results.append(("TCP Connection", test_port()))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name:<20} {status}")
    
    print("-" * 40)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your network is working.")
    else:
        print("\n⚠ Some tests failed. You can still proceed with scanning.")
        print("  Try using 'localhost' or 'scanme.nmap.org' for testing.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
