from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import json
from .models import DomainRequest, OsintAnalysisResult
from .database import init_db, SessionLocal, ReportCache
from .osint_modules import analyze_whois, analyze_dns, scan_ports, enumerate_subdomains

app = FastAPI(
    title="OSINT Domain Analyzer API",
    description="Public Open Source Intelligence Domain Reconnaissance Tool",
    version="2.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directory for screenshots if present
os.makedirs("/app/screenshots", exist_ok=True)
app.mount("/screenshots", StaticFiles(directory="/app/screenshots"), name="screenshots")

@app.on_event("startup")
def on_startup():
    try:
        init_db()
    except Exception as e:
        print(f"Warning: Database initialization error: {e}")

@app.get("/")
def read_root():
    return {"status": "online", "service": "OSINT Domain Analyzer v2 API", "docs": "/docs"}

@app.get("/api/health")
def health_check():
    return {"status": "healthy"}

@app.post("/api/analyze", response_model=OsintAnalysisResult)
def analyze_domain(req: DomainRequest):
    domain = req.domain.strip().lower()
    if not domain:
        raise HTTPException(status_code=400, detail="Domain parameter is required")

    # Perform analysis
    whois_data = analyze_whois(domain)
    dns_data = analyze_dns(domain)
    ports_data = scan_ports(domain)
    subdomains_data = enumerate_subdomains(domain)

    # Calculate basic risk score
    risk = 10
    if len(ports_data) > 2:
        risk += 20
    if len(subdomains_data) > 5:
        risk += 15

    return OsintAnalysisResult(
        domain=domain,
        risk_score=min(risk, 100),
        whois=whois_data,
        dns=dns_data,
        open_ports=ports_data,
        subdomains=subdomains_data,
        cached=False
    )
