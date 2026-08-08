import dns.resolver
import whois
import socket
import requests
from typing import Dict, Any, List

def analyze_whois(domain: str) -> Dict[str, Any]:
    try:
        w = whois.whois(domain)
        return {
            "registrar": w.registrar if hasattr(w, 'registrar') else "N/A",
            "creation_date": str(w.creation_date) if hasattr(w, 'creation_date') else "N/A",
            "expiration_date": str(w.expiration_date) if hasattr(w, 'expiration_date') else "N/A",
            "name_servers": list(w.name_servers) if hasattr(w, 'name_servers') and w.name_servers else [],
            "status": list(w.status) if hasattr(w, 'status') and w.status else []
        }
    except Exception as e:
        return {"error": str(e)}

def analyze_dns(domain: str) -> Dict[str, List[str]]:
    records = {"A": [], "AAAA": [], "MX": [], "TXT": [], "CNAME": [], "NS": []}
    for rtype in records.keys():
        try:
            answers = dns.resolver.resolve(domain, rtype)
            records[rtype] = [str(rdata) for rdata in answers]
        except Exception:
            pass
    return records

def scan_ports(domain: str, ports: List[int] = [21, 22, 80, 443, 8080]) -> List[Dict[str, Any]]:
    results = []
    try:
        ip = socket.gethostbyname(domain)
        for port in ports:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1.0)
            res = sock.connect_ex((ip, port))
            if res == 0:
                results.append({"port": port, "service": "known", "state": "open"})
            sock.close()
    except Exception:
        pass
    return results

def enumerate_subdomains(domain: str) -> List[str]:
    subdomains = set()
    try:
        url = f"https://crt.sh/?q=%.{domain}&output=json"
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            data = res.json()
            for entry in data:
                name = entry.get('name_value')
                if name:
                    for sub in name.split('\n'):
                        subdomains.add(sub.strip())
    except Exception:
        pass
    return sorted(list(subdomains))[:20]
