from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class DomainRequest(BaseModel):
    domain: str = Field(..., example="example.com")

class WhoisInfo(BaseModel):
    registrar: Optional[str] = None
    creation_date: Optional[str] = None
    expiration_date: Optional[str] = None
    name_servers: Optional[List[str]] = []
    status: Optional[List[str]] = []
    raw_text: Optional[str] = None

class DnsRecords(BaseModel):
    A: Optional[List[str]] = []
    AAAA: Optional[List[str]] = []
    MX: Optional[List[str]] = []
    TXT: Optional[List[str]] = []
    CNAME: Optional[List[str]] = []
    NS: Optional[List[str]] = []

class PortStatus(BaseModel):
    port: int
    service: str
    state: str

class OsintAnalysisResult(BaseModel):
    domain: str
    risk_score: int = 0
    whois: Optional[WhoisInfo] = None
    dns: Optional[DnsRecords] = None
    open_ports: Optional[List[PortStatus]] = []
    subdomains: Optional[List[str]] = []
    tech_stack: Optional[List[str]] = []
    ssl_valid: Optional[bool] = None
    screenshot_url: Optional[str] = None
    cached: Optional[bool] = False
