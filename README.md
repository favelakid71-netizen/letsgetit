# letsgetit 🔍

A simple, friendly PowerShell terminal tool for quick OSINT reconnaissance on phone numbers, IP addresses, and websites. Works on Windows and Termux.

## Features

✅ **Phone Number Lookup** – Get carrier, country, validity, and line type  
✅ **IP Geolocation** – Locate any IP address with city, region, and coordinates  
✅ **Website Lookup** – Resolve domains to IPs and get location details  
✅ **Phone-to-IP Tracking** – Attempt to trace phone numbers to associated IPs  
✅ **Clean Text Menu** – Easy navigation, no confusion  
✅ **Colored Output** – Beautiful, readable results  
✅ **Error Handling** – Handles bad input and network issues gracefully  
✅ **Cross-Platform** – Windows & Termux compatible  

## Screenshots

```
╔═══════════════════════════════════════╗
║      🔍 LETSGETIT - OSINT TOOL        ║
║   Phone • IP • Website Reconnaissance ║
╚═══════════════════════════════════════╝

[1] 📱 Phone Number Lookup
[2] 🌍 IP Address Geolocation  
[3] 🌐 Website Domain Lookup
[4] 📍 Phone to IP Tracker
[5] ⚙️  Settings
[0] ❌ Exit

Choose an option (0-5): 
```

## Installation

### Prerequisites
- PowerShell 5.0+ (Windows) or Termux (Android)
- Python 3.7+
- Internet connection

### Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/favelakid71-netizen/letsgetit.git
   cd letsgetit
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the tool:**
   
   **Windows:**
   ```powershell
   .\run.ps1
   ```
   
   **Termux:**
   ```bash
   bash run.sh
   ```

## Usage

### Phone Number Lookup
- Enter a phone number with country code (e.g., `+1 555-1234567`)
- Get: Carrier, country, line type, validity
- Bonus: Attempt to find associated IP addresses

### IP Geolocation
- Enter any IPv4 or IPv6 address
- Get: City, region, country, latitude/longitude, ISP, timezone
- See location on a simple map format

### Website Domain Lookup
- Enter a domain (e.g., `example.com`)
- Tool resolves DNS and gets IP
- Shows IP geolocation data

### Phone to IP Tracker
- Enter a phone number
- Tool attempts to:
  - Find phone owner information
  - Resolve to associated IP addresses
  - Geo-locate the result

## Configuration

Edit `config.json` to customize:
- API endpoints
- Timeout settings
- Output colors
- Rate limiting

```json
{
  "apis": {
    "ip_api": "https://ip-api.com/json",
    "phoneinfoga": "http://localhost:5000/api/v2"
  },
  "timeout": 10,
  "color_enabled": true
}
```

## Troubleshooting

### "API connection failed"
- Check your internet connection
- Verify the API endpoint in `config.json`
- Some APIs may have rate limits – wait a moment and try again

### "Invalid phone number format"
- Use international format: `+[country code][number]`
- Example: `+1 555-123-4567`

### "No results found"
- The lookup service may not have data for this input
- Try a different number/IP/domain
- Some phone numbers are unlisted or private

### Termux Errors
- Ensure Python is installed: `pkg install python`
- Grant permissions if prompted
- Try running with `bash run.sh` instead of `./run.ps1`

## API Sources

- **Phone Lookup:** PhoneInfoga (local API optional) + multiple free sources
- **IP Geolocation:** ip-api.com (free tier, no key required)
- **DNS Resolution:** Built-in PowerShell/system commands

## Disclaimer

⚠️ **Educational & Authorized Use Only**  
This tool is for authorized security research and reconnaissance on your own assets only. Unauthorized access to computer systems is illegal. Always obtain proper authorization before using this tool.

## License

MIT License – See LICENSE file for details

## Author

Built by favelakid71-netizen

---

**Start your reconnaissance now:** `./run.ps1` (Windows) or `bash run.sh` (Termux)
