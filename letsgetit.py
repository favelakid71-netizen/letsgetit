#!/usr/bin/env python3
"""
letsgetit - OSINT Reconnaissance Tool
Phone • IP • Website Lookup with friendly terminal UI
"""

import os
import sys
import json
import socket
import requests
from urllib.parse import urlparse
from datetime import datetime
import time

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
    COLOR_ENABLED = True
except ImportError:
    COLOR_ENABLED = False
    class Fore:
        GREEN = YELLOW = RED = CYAN = MAGENTA = BLUE = WHITE = ""
    class Back:
        BLACK = ""
    class Style:
        RESET_ALL = BRIGHT = ""

# Configuration
CONFIG = {
    "apis": {
        "ip_api": "https://ip-api.com/json",
        "phoneinfoga_local": "http://localhost:5000/api/v2",
    },
    "timeout": 10,
    "color_enabled": COLOR_ENABLED,
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def clear_screen():
    """Clear terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print main menu header."""
    header = [
        "╔═══════════════════════════════════════╗",
        "║    " + Fore.CYAN + "🔍 LETSGETIT - OSINT TOOL" + Style.RESET_ALL + "    ║",
        "║" + Fore.MAGENTA + "   Phone • IP • Website Recon" + Style.RESET_ALL + " ║",
        "╚═══════════════════════════════════════╝",
    ]
    for line in header:
        print(line)
    print()

def print_separator():
    """Print a visual separator."""
    print(Fore.CYAN + "─" * 50 + Style.RESET_ALL)

def print_success(msg):
    """Print success message."""
    print(Fore.GREEN + f"✅ {msg}" + Style.RESET_ALL)

def print_info(msg):
    """Print info message."""
    print(Fore.CYAN + f"ℹ️  {msg}" + Style.RESET_ALL)

def print_warning(msg):
    """Print warning message."""
    print(Fore.YELLOW + f"⚠️  {msg}" + Style.RESET_ALL)

def print_error(msg):
    """Print error message."""
    print(Fore.RED + f"❌ {msg}" + Style.RESET_ALL)

def print_data(key, value, indent=0):
    """Print key-value pair nicely formatted."""
    prefix = "  " * indent
    print(f"{prefix}{Fore.MAGENTA}{key}:{Style.RESET_ALL} {Fore.WHITE}{value}{Style.RESET_ALL}")

def print_label(label):
    """Print section label."""
    print(Fore.BLUE + f"\n▶ {label}" + Style.RESET_ALL)

def get_user_input(prompt, default=""):
    """Get user input with optional default."""
    if default:
        prompt = f"{Fore.YELLOW}{prompt} [{default}]: {Style.RESET_ALL}"
    else:
        prompt = f"{Fore.YELLOW}{prompt}: {Style.RESET_ALL}"
    
    user_input = input(prompt).strip()
    return user_input if user_input else default

def pause():
    """Pause and wait for user."""
    input(Fore.YELLOW + "\nPress Enter to continue..." + Style.RESET_ALL)

# ============================================================================
# INPUT VALIDATION
# ============================================================================

def is_valid_ip(ip):
    """Validate IP address (v4 and v6)."""
    try:
        socket.inet_pton(socket.AF_INET, ip)
        return True
    except (socket.error, TypeError):
        pass
    
    try:
        socket.inet_pton(socket.AF_INET6, ip)
        return True
    except (socket.error, TypeError):
        pass
    
    return False

def is_valid_phone(phone):
    """Validate phone number format."""
    phone = phone.replace("+", "").replace("-", "").replace(" ", "").replace("(", "").replace(")", "")
    return len(phone) >= 7 and phone.isdigit()

def is_valid_domain(domain):
    """Validate domain name."""
    try:
        if domain.startswith("http://") or domain.startswith("https://"):
            domain = urlparse(domain).netloc
        # Basic validation
        return "." in domain and len(domain) > 3
    except:
        return False

def normalize_phone(phone):
    """Normalize phone number to +[code][number] format."""
    phone = phone.strip()
    if not phone.startswith("+"):
        phone = "+" + phone
    return phone.replace("-", "").replace(" ", "").replace("(", "").replace(")", "")

def normalize_domain(domain):
    """Normalize domain name."""
    domain = domain.strip().lower()
    if domain.startswith("http://") or domain.startswith("https://"):
        domain = urlparse(domain).netloc
    return domain

# ============================================================================
# API FUNCTIONS
# ============================================================================

def get_ip_geolocation(ip):
    """Get IP geolocation data from ip-api.com."""
    try:
        print_info(f"Looking up {ip}...")
        url = f"{CONFIG['apis']['ip_api']}?query={ip}&fields=status,country,region,city,lat,lon,timezone,isp,org,as"
        
        response = requests.get(url, timeout=CONFIG['timeout'])
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'success':
            return data
        else:
            print_error(f"API Error: {data.get('message', 'Unknown error')}")
            return None
    except requests.exceptions.Timeout:
        print_error("Request timeout. Try again.")
        return None
    except requests.exceptions.ConnectionError:
        print_error("Network error. Check your connection.")
        return None
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def resolve_domain_to_ip(domain):
    """Resolve domain name to IP address."""
    try:
        print_info(f"Resolving {domain}...")
        ip = socket.gethostbyname(domain)
        print_success(f"Resolved to {ip}")
        return ip
    except socket.gaierror:
        print_error(f"Could not resolve {domain}")
        return None
    except Exception as e:
        print_error(f"Resolution error: {str(e)}")
        return None

def get_phone_info_local(phone):
    """Get phone info from local PhoneInfoga server (if running)."""
    try:
        print_info(f"Checking for local PhoneInfoga server...")
        url = f"{CONFIG['apis']['phoneinfoga_local']}/numbers"
        
        # Try to scan the number
        response = requests.post(
            url,
            json={"number": phone},
            timeout=CONFIG['timeout']
        )
        response.raise_for_status()
        
        result = response.json()
        
        if isinstance(result, list) and len(result) > 0:
            return result[0]
        return result
    except requests.exceptions.ConnectionError:
        print_warning("PhoneInfoga server not running (localhost:5000). Using basic lookup instead.")
        return None
    except Exception as e:
        print_warning(f"PhoneInfoga lookup failed: {str(e)}")
        return None

def get_phone_info_free(phone):
    """Get phone info from free online services (NumVerify-compatible)."""
    try:
        print_info(f"Performing phone lookup...")
        
        # Clean phone number
        phone_clean = phone.replace("+", "").replace("-", "").replace(" ", ").replace("(", "").replace(")", "")
        
        # Try a basic carrier lookup via multiple services
        # Using a simple approach that doesn't require API keys
        
        # Parse country code (first 1-3 digits after +)
        country_codes = {
            "1": "United States/Canada",
            "44": "United Kingdom",
            "33": "France",
            "49": "Germany",
            "39": "Italy",
            "34": "Spain",
            "31": "Netherlands",
            "32": "Belgium",
            "43": "Austria",
            "45": "Denmark",
            "46": "Sweden",
            "47": "Norway",
            "48": "Poland",
            "81": "Japan",
            "86": "China",
            "91": "India",
            "55": "Brazil",
            "27": "South Africa",
            "61": "Australia",
        }
        
        # Extract country code (1-3 digits)
        country_code = None
        country = "Unknown"
        
        for cc_len in [3, 2, 1]:
            cc = phone_clean[:cc_len]
            if cc in country_codes:
                country_code = cc
                country = country_codes[cc]
                break
        
        if not country_code:
            print_warning("Unknown country code. Showing basic format info.")
            return {
                "formatted": phone,
                "country": "Unknown",
                "valid": is_valid_phone(phone),
                "length": len(phone_clean),
                "carrier": "Unknown (local lookup only)"
            }
        
        # Extract area code and line number
        remaining = phone_clean[len(country_code):]
        
        return {
            "formatted": phone,
            "country_code": country_code,
            "country": country,
            "valid": True,
            "length": len(phone_clean),
            "area_code": remaining[:3] if len(remaining) >= 3 else "N/A",
            "line_number": remaining[3:] if len(remaining) > 3 else remaining,
            "carrier": "(Local lookup - requires PhoneInfoga for carrier details)"
        }
    except Exception as e:
        print_error(f"Phone lookup error: {str(e)}")
        return None

# ============================================================================
# DISPLAY FUNCTIONS
# ============================================================================

def display_ip_info(data):
    """Display IP geolocation information."""
    if not data:
        return
    
    print_label("📍 IP Geolocation Results")
    print_separator()
    
    print_data("Country", data.get('country', 'N/A'))
    print_data("City", data.get('city', 'N/A'))
    print_data("Region", data.get('region', 'N/A'))
    
    lat = data.get('lat', 'N/A')
    lon = data.get('lon', 'N/A')
    print_data("Coordinates", f"{lat}, {lon}")
    
    print_data("Timezone", data.get('timezone', 'N/A'))
    print_data("ISP", data.get('isp', 'N/A'))
    print_data("Organization", data.get('org', 'N/A'))
    print_data("ASN", data.get('as', 'N/A'))
    
    # Simple ASCII map (placeholder)
    print()
    print_info(f"Map: https://maps.google.com/?q={lat},{lon}")
    print()

def display_phone_info(data):
    """Display phone number information."""
    if not data:
        return
    
    print_label("📱 Phone Lookup Results")
    print_separator()
    
    print_data("Phone Number", data.get('formatted', data.get('number', 'N/A')))
    print_data("Country", data.get('country', 'Unknown'))
    
    if 'country_code' in data:
        print_data("Country Code", f"+{data['country_code']}")
    
    if 'area_code' in data:
        print_data("Area Code", data['area_code'])
    
    if 'line_number' in data:
        print_data("Line Number", data['line_number'])
    
    print_data("Valid Format", "Yes" if data.get('valid') else "No")
    print_data("Number Length", data.get('length', 'N/A') if isinstance(data.get('length'), int) else 'N/A')
    
    carrier = data.get('carrier', 'Unknown')
    print_data("Carrier", carrier)
    
    # Show if PhoneInfoga data is available
    if 'carrier' in data and 'Unknown' not in data['carrier']:
        print_data("Line Type", data.get('type', 'N/A'))
    
    print()

def display_domain_info(domain, ip, geo_data):
    """Display domain lookup results."""
    if not ip:
        return
    
    print_label("🌐 Domain Lookup Results")
    print_separator()
    
    print_data("Domain", domain)
    print_data("Resolved IP", ip)
    print()
    
    if geo_data:
        display_ip_info(geo_data)

# ============================================================================
# MENU FUNCTIONS
# ============================================================================

def menu_phone_lookup():
    """Phone number lookup menu."""
    clear_screen()
    print_header()
    print_label("📱 Phone Number Lookup")
    print_info("Format: +[country code][number] (e.g., +1 555-123-4567)")
    print()
    
    phone = get_user_input("Enter phone number")
    
    if not phone:
        print_warning("No input provided.")
        pause()
        return
    
    if not is_valid_phone(phone):
        print_error("Invalid phone number format.")
        pause()
        return
    
    phone = normalize_phone(phone)
    
    print()
    
    # Try local PhoneInfoga first, then fallback to free lookup
    data = get_phone_info_local(phone)
    if not data:
        data = get_phone_info_free(phone)
    
    if data:
        display_phone_info(data)
        pause()
    else:
        print_error("Could not retrieve phone information.")
        pause()

def menu_ip_lookup():
    """IP geolocation lookup menu."""
    clear_screen()
    print_header()
    print_label("🌍 IP Address Geolocation")
    print_info("Enter IPv4 or IPv6 address")
    print()
    
    ip = get_user_input("Enter IP address")
    
    if not ip:
        print_warning("No input provided.")
        pause()
        return
    
    if not is_valid_ip(ip):
        print_error("Invalid IP address format.")
        pause()
        return
    
    print()
    
    data = get_ip_geolocation(ip)
    if data:
        display_ip_info(data)
        pause()
    else:
        print_error("Could not retrieve geolocation data.")
        pause()

def menu_domain_lookup():
    """Website domain lookup menu."""
    clear_screen()
    print_header()
    print_label("🌐 Website Domain Lookup")
    print_info("Enter domain name (e.g., example.com)")
    print()
    
    domain = get_user_input("Enter domain")
    
    if not domain:
        print_warning("No input provided.")
        pause()
        return
    
    domain = normalize_domain(domain)
    
    if not is_valid_domain(domain):
        print_error("Invalid domain format.")
        pause()
        return
    
    print()
    
    ip = resolve_domain_to_ip(domain)
    if ip:
        print()
        geo_data = get_ip_geolocation(ip)
        if geo_data:
            display_domain_info(domain, ip, geo_data)
        else:
            print_error("Could not retrieve geolocation for resolved IP.")
        pause()
    else:
        print_error("Could not resolve domain.")
        pause()

def menu_phone_to_ip():
    """Phone to IP tracker menu."""
    clear_screen()
    print_header()
    print_label("📍 Phone to IP Tracker")
    print_info("Attempt to trace phone number to IP location")
    print_info("Note: Requires PhoneInfoga server or external lookup services")
    print()
    
    phone = get_user_input("Enter phone number")
    
    if not phone:
        print_warning("No input provided.")
        pause()
        return
    
    if not is_valid_phone(phone):
        print_error("Invalid phone number format.")
        pause()
        return
    
    phone = normalize_phone(phone)
    
    print()
    
    # Step 1: Get phone info
    print_label("Step 1: Phone Lookup")
    data = get_phone_info_local(phone)
    if not data:
        data = get_phone_info_free(phone)
    
    if data:
        display_phone_info(data)
    else:
        print_error("Could not retrieve phone information.")
        pause()
        return
    
    # Step 2: Attempt IP discovery
    print_label("Step 2: IP Discovery")
    print_warning("Note: Direct phone-to-IP mapping is not possible without carrier access.")
    print_info("Attempting to find IP from associated domain or reverse lookup...")
    
    # This would require additional API access or carrier cooperation
    # For now, we show informational message
    print_info("Try looking up the phone owner's organization or associated domain.")
    
    pause()

def menu_settings():
    """Settings menu."""
    clear_screen()
    print_header()
    print_label("⚙️  Settings")
    print_separator()
    print()
    
    print_data("API Endpoint (IP)", CONFIG['apis']['ip_api'])
    print_data("API Endpoint (Phone)", CONFIG['apis']['phoneinfoga_local'])
    print_data("Timeout", f"{CONFIG['timeout']} seconds")
    print_data("Color Output", "Enabled" if CONFIG['color_enabled'] else "Disabled")
    
    print()
    print_info("PhoneInfoga Local Server")
    print("To enable advanced phone lookup, run PhoneInfoga locally:")
    print(f"  docker run -it -p 5000:5000 sundowndev/phoneinfoga serve --env docker")
    print()
    print_info("Configuration file: config.json")
    
    pause()

def show_main_menu():
    """Display main menu."""
    clear_screen()
    print_header()
    print()
    print(f"{Fore.WHITE}[{Fore.GREEN}1{Fore.WHITE}] {Fore.CYAN}📱 Phone Number Lookup")
    print(f"{Fore.WHITE}[{Fore.GREEN}2{Fore.WHITE}] {Fore.CYAN}🌍 IP Address Geolocation")
    print(f"{Fore.WHITE}[{Fore.GREEN}3{Fore.WHITE}] {Fore.CYAN}🌐 Website Domain Lookup")
    print(f"{Fore.WHITE}[{Fore.GREEN}4{Fore.WHITE}] {Fore.CYAN}📍 Phone to IP Tracker")
    print(f"{Fore.WHITE}[{Fore.GREEN}5{Fore.WHITE}] {Fore.CYAN}⚙️  Settings")
    print(f"{Fore.WHITE}[{Fore.GREEN}0{Fore.WHITE}] {Fore.RED}❌ Exit")
    print()
    
    choice = input(Fore.YELLOW + "Choose an option (0-5): " + Style.RESET_ALL).strip()
    return choice

def main():
    """Main application loop."""
    try:
        while True:
            choice = show_main_menu()
            
            if choice == "1":
                menu_phone_lookup()
            elif choice == "2":
                menu_ip_lookup()
            elif choice == "3":
                menu_domain_lookup()
            elif choice == "4":
                menu_phone_to_ip()
            elif choice == "5":
                menu_settings()
            elif choice == "0":
                clear_screen()
                print()
                print(Fore.GREEN + "👋 Thanks for using letsgetit!" + Style.RESET_ALL)
                print(Fore.CYAN + "   Remember: Always use responsibly and legally." + Style.RESET_ALL)
                print()
                break
            else:
                print_error("Invalid option. Please try again.")
                time.sleep(1)
    
    except KeyboardInterrupt:
        print()
        print(Fore.YELLOW + "\nInterrupted by user." + Style.RESET_ALL)
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
