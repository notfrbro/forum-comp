import requests
from bs4 import BeautifulSoup
import re
import os

LOGIN_URL = "https://forums.hzgaming.net/login.php?do=login"
LOGIN_PAGE = "https://forums.hzgaming.net/login.php"
FORUM_URL = "https://forums.hzgaming.net/forumdisplay.php/26-Player-Complaints"

# Use environment variables or prompt for credentials
USERNAME = os.getenv("FORUM_USERNAME", "Ranga")
PASSWORD = os.getenv("FORUM_PASSWORD", "Atulkrishna@2005kochi")

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Referer": "https://forums.hzgaming.net/",
})


def get_security_token():
    """Extract security token from login page"""
    try:
        response = session.get(LOGIN_PAGE)
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Look for security token in hidden input field
        token_input = soup.find("input", {"name": "securitytoken"})
        if token_input and token_input.get("value"):
            return token_input["value"]
        
        # Alternative: extract from form action or page source
        match = re.search(r'securitytoken["\s:=]+([a-f0-9-]+)', response.text, re.I)
        if match:
            return match.group(1)
            
        return "guest"
    except Exception as e:
        print(f"[!] Error getting security token: {e}")
        return "guest"


def login():
    print("[+] Getting security token...")
    security_token = get_security_token()
    print(f"[+] Security token: {security_token}")
    
    print("[+] Logging in...")
    
    payload = {
        "vb_login_username": USERNAME,
        "vb_login_password": PASSWORD,
        "cookieuser": "1",
        "s": "",
        "securitytoken": security_token,
        "do": "login",
    }
    
    try:
        response = session.post(LOGIN_URL, data=payload, allow_redirects=True)
        
        # Check multiple indicators of successful login
        success_indicators = [
            "Thank you for logging in",
            "Log Out",
            "Welcome back",
            USERNAME in response.text
        ]
        
        if any(indicator in response.text for indicator in success_indicators):
            print("[+] Login successful!")
            return True
        else:
            print("[!] Login may have failed. Check debug_login.html")
            with open("debug_login.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            return False
            
    except requests.RequestException as e:
        print(f"[!] Login request failed: {e}")
        return False


def fetch_titles():
    print("[+] Fetching forum page...")
    
    try:
        response = session.get(FORUM_URL)
        html = response.text
        
        with open("debug_forum.html", "w", encoding="utf-8") as f:
            f.write(html)
        
        soup = BeautifulSoup(html, "html.parser")
        
        # Try multiple selectors for thread titles
        selectors = [
            "a.title",                          # Common vBulletin selector
            "h3.threadtitle a",                 # Alternative
            "a[id^='thread_title_']",          # ID-based selector
            ".threadbit .threadtitle a",       # Class-based
        ]
        
        titles = []
        for selector in selectors:
            threads = soup.select(selector)
            if threads:
                titles = [t.text.strip() for t in threads if t.text.strip()]
                print(f"[+] Used selector: {selector}")
                break
        
        if not titles:
            print("[!] No titles found. Check debug_forum.html for HTML structure.")
        else:
            print(f"[+] Found {len(titles)} thread titles:")
            for t in titles[:10]:
                print(f" • {t}")
        
        return titles
        
    except requests.RequestException as e:
        print(f"[!] Error fetching forum: {e}")
        return []


def check_name(name):
    """Search for a name in thread titles"""
    titles = fetch_titles()
    
    if not titles:
        print("[!] No titles to search.")
        return
    
    # Normalize search term
    norm = name.lower().replace("_", " ")
    
    # Find matches
    matches = [t for t in titles if norm in t.lower().replace("_", " ")]
    
    print(f"\n[+] Searching for: '{name}'")
    print(f"[+] Matches found: {len(matches)}\n")
    
    if matches:
        for i, m in enumerate(matches, 1):
            print(f" {i}. {m}")
    else:
        print(" No matches found.")


if __name__ == "__main__":
    if login():
        check_name("Ranga Dunne")
    else:
        print("\n[!] Cannot proceed without successful login.")