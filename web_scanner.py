#!/usr/bin/env python3
"""
Web Directory Scanner - Tool for discovering hidden directories and files
Educational purposes only!
"""

import requests
import sys
import threading
from queue import Queue
from datetime import datetime
import time
from urllib.parse import urljoin

# Colors for beautiful output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

# Common directories and files to scan
COMMON_PATHS = [
    # Admin panels
    "admin", "administrator", "admin.php", "admin.aspx", "admin.jsp",
    "wp-admin", "wp-login.php", "login", "login.php", "auth",
    
    # Backup files
    "backup", "backups", "bak", "old", "backup.zip", "backup.rar",
    "backup.tar.gz", "backup.sql", "database.sql", "dump.sql",
    
    # Configuration
    "config", "configuration", "settings", ".env", ".git", ".git/config",
    "wp-config.php", "config.php", "conf.php", "settings.php",
    
    # Hidden files
    "robots.txt", "sitemap.xml", "crossdomain.xml", "humans.txt",
    ".htaccess", ".htpasswd", "security.txt",
    
    # API endpoints
    "api", "api/v1", "api/v2", "swagger", "swagger.json", "openapi.json",
    
    # Development
    "test", "tests", "dev", "development", "staging", "stage",
    "debug", "debug.php", "info.php", "phpinfo.php",
    
    # Upload directories
    "uploads", "upload", "files", "download", "images", "img",
    
    # Sensitive paths
    "phpmyadmin", "mysql", "dbadmin", "pma", "adminer",
    "webmail", "mail", "cpanel", "whm",
    
    # Common files
    "index.php", "index.html", "index.asp", "default.aspx",
    "README.md", "CHANGELOG.md", "LICENSE", "LICENSE.txt",
    
    # Other interesting
    "hidden", "secret", "private", "internal", "restricted"
]

def check_path(url, path, results, timeout=5):
    """Check if path exists on target"""
    full_url = urljoin(url, path)
    
    try:
        start_time = time.time()
        response = requests.get(full_url, timeout=timeout, allow_redirects=False)
        elapsed = time.time() - start_time
        
        status = response.status_code
        
        if status == 200:
            print(f"{Colors.GREEN}[200] FOUND{Colors.RESET} {full_url} ({elapsed:.2f}s)")
            results.append((full_url, status, "Found", elapsed))
        elif status == 403:
            print(f"{Colors.BLUE}[403] FORBIDDEN{Colors.RESET} {full_url} (exists but access denied)")
            results.append((full_url, status, "Forbidden", elapsed))
        elif status == 401:
            print(f"{Colors.PURPLE}[401] AUTH REQUIRED{Colors.RESET} {full_url}")
            results.append((full_url, status, "Authentication Required", elapsed))
        elif status == 301 or status == 302:
            location = response.headers.get('Location', 'unknown')
            print(f"{Colors.YELLOW}[{status}] REDIRECT{Colors.RESET} {full_url} → {location}")
            results.append((full_url, status, f"Redirect to {location}", elapsed))
        elif status == 500:
            print(f"{Colors.RED}[500] ERROR{Colors.RESET} {full_url} (server error)")
        else:
            # Silent for other status codes (404, 400, etc.)
            pass
            
    except requests.exceptions.Timeout:
        pass
    except requests.exceptions.ConnectionError:
        print(f"{Colors.RED}[!] Connection error: {full_url}{Colors.RESET}")
    except Exception as e:
        pass

def worker(url, results, queue, timeout):
    """Worker thread function"""
    while True:
        path = queue.get()
        if path is None:
            break
        check_path(url, path, results, timeout)
        queue.task_done()

def scan_website(url, threads=30, timeout=5):
    """Main scanning function"""
    print("=" * 70)
    print(f"{Colors.CYAN}🌐 Web Directory Scanner - Professional Tool{Colors.RESET}")
    print("=" * 70)
    print(f"{Colors.BLUE}[*] Target:{Colors.RESET} {url}")
    print(f"{Colors.BLUE}[*] Threads:{Colors.RESET} {threads}")
    print(f"{Colors.BLUE}[*] Timeout:{Colors.RESET} {timeout}s")
    print(f"{Colors.BLUE}[*] Paths to check:{Colors.RESET} {len(COMMON_PATHS)}")
    print(f"{Colors.BLUE}[*] Start time:{Colors.RESET} {datetime.now()}")
    print("=" * 70)
    print(f"{Colors.YELLOW}[*] Scanning... (Ctrl+C to stop){Colors.RESET}\n")
    
    results = []
    queue = Queue()
    
    # Fill queue with paths
    for path in COMMON_PATHS:
        queue.put(path)
    
    # Start worker threads
    for _ in range(threads):
        t = threading.Thread(target=worker, args=(url, results, queue, timeout))
        t.daemon = True
        t.start()
    
    # Wait for completion
    queue.join()
    
    # Print summary
    print("\n" + "=" * 70)
    print(f"{Colors.GREEN}[✓] Scan completed!{Colors.RESET}")
    print(f"{Colors.BLUE}[*] End time:{Colors.RESET} {datetime.now()}")
    print(f"{Colors.BLUE}[*] Found interesting paths:{Colors.RESET} {len(results)}")
    print("=" * 70)
    
    # Save results to file
    if results:
        filename = f"scan_{url.replace('https://', '').replace('http://', '').replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write(f"Web Directory Scan Results\n")
            f.write(f"Target: {url}\n")
            f.write(f"Scan time: {datetime.now()}\n")
            f.write(f"Found: {len(results)} interesting paths\n")
            f.write("=" * 70 + "\n\n")
            for path, status, description, elapsed in results:
                f.write(f"[{status}] {description}: {path}\n")
        
        print(f"{Colors.GREEN}[+] Results saved to {filename}{Colors.RESET}")
    
    return results

def main():
    if len(sys.argv) < 2:
        print(f"{Colors.RED}Usage:{Colors.RESET} python3 web_scanner.py <url> [threads]")
        print(f"\n{Colors.YELLOW}Examples:{Colors.RESET}")
        print(f"  python3 web_scanner.py http://testphp.vulnweb.com")
        print(f"  python3 web_scanner.py https://scanme.nmap.org 50")
        print(f"\n{Colors.CYAN}Legal:{Colors.RESET} Only use on authorized targets!")
        sys.exit(1)
    
    url = sys.argv[1]
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    
    # Add http:// if not specified
    if not url.startswith("http"):
        url = "http://" + url
    
    # Ensure trailing slash
    if not url.endswith("/"):
        url += "/"
    
    try:
        scan_website(url, threads)
    except KeyboardInterrupt:
        print(f"\n{Colors.RED}[!] Scan interrupted by user{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.RED}[!] Error: {e}{Colors.RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()
