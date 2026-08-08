# OSINT Domain Analyzer v2 (`osint-analyzer`)

> **Propósito:** Plataforma web para inteligencia de fuentes abiertas (OSINT) y análisis de superficie de ataque.  
> **Infraestructura Sugerida:** VPS Linux (Ubuntu, Debian, etc.) con Docker y Docker Compose.

---

## 📌 1. Resumen Ejecutivo

`osint-analyzer` es una herramienta web de inteligencia de fuentes abiertas (**OSINT**) diseñada para la auditoría de seguridad, reconocimiento de superficie de ataque y análisis de riesgos en dominios web.

La plataforma permite ingresar un dominio objetivo y genera automáticamente un informe interactivo con puntaje de riesgo (*Risk Score*), detección de subdominios, escaneo de puertos, análisis SSL/DNS, verificación de brechas en correos, captura automatizada de pantalla y exportación de reportes en formatos **PDF** y **JSON**.

---

## 🏗️ 2. Arquitectura del Sistema

La solución está completamente contenedorizada mediante **Docker Compose** y diseñada para ser desplegada tras un proxy reverso (como Nginx, Traefik o Caddy) con una capa de autenticación básica (**Basic Auth**) o similar para proteger el acceso.

```text
[ Cliente / Browser ]
        │
        ▼ (HTTPS Port 443)
[ Proxy Reverso / Nginx ]
  │  ├── Basic Auth (Opcional pero recomendado)
  │  └── Proxy Pass
        │
        ▼ (http://127.0.0.1:8098)
[ Contenedor: osint_frontend ] (React + Vite + Nginx Internal)
  │  ├── Sirve SPA estática optimizada
  │  └── Proxy /api/ ───► http://osint_backend:8000
        │
        ├──► [ Contenedor: osint_backend ] (FastAPI + Python 3.11 + Playwright)
        │      └── Procesa módulos OSINT y capturas de pantalla
        │
        └──► [ Contenedor: osint_db ] (PostgreSQL 15 Alpine)
               └── Mantiene caché de reportes (24 hrs) y logs
```

---

## ⚙️ 3. Mapeo de Contenedores y Puertos

Por defecto, los servicios exponen puertos localmente (`127.0.0.1`) para evitar exposición pública no autorizada de la base de datos o APIs internas. Deberás configurar tu proxy reverso para apuntar al puerto del frontend.

| Nombre del Contenedor | Imagen Docker | Puerto Host / Interno | Descripción |
| :--- | :--- | :--- | :--- |
| **`osint_frontend`** | `osint-analyzer-frontend` | `127.0.0.1:8098` ➔ `80/tcp` | Interfaz React de usuario servida por Nginx. |
| **`osint_backend`** | `osint-analyzer-backend` | `127.0.0.1:8099` ➔ `8000/tcp` | API FastAPI + Playwright Headless Chromium. |
| **`osint_db`** | `postgres:15-alpine` | `127.0.0.1:5436` ➔ `5432/tcp` | Base de datos PostgreSQL para caché y logs. |

### Volumenes Persistentes:
* **Base de Datos:** `postgres_data`
* **Capturas de Pantalla:** `screenshots_data` (Montado en `/app/screenshots`)

---

## 🔒 4. Recomendaciones de Seguridad para Producción

Si vas a desplegar esta herramienta en un entorno de producción o VPS expuesto a internet, se recomienda encarecidamente:
1.  **Proxy Reverso con SSL:** Usar Nginx, Traefik o Caddy para manejar certificados HTTPS (ej. Let's Encrypt). No expongas los puertos `8098` o `8099` directamente al exterior.
2.  **Protección de Acceso (Basic Auth):** Configurar autenticación básica a nivel del proxy para restringir el acceso a la plataforma solo a personal autorizado.
    * *Ejemplo en Nginx:* `htpasswd -c /etc/nginx/.htpasswd <tu_usuario>`

---

## 🧠 5. Módulos OSINT Incluidos

1. **Red y Base:** WHOIS, DNS (A, AAAA, MX, TXT, CNAME, NS, SOA, PTR), HTTP Headers, Geolocalización IP y ASN.
2. **Superficie de Ataque:** Enumeración de subdominios (`crt.sh` + `HackerTarget`), escaneo de 21 puertos comunes, detección de tecnologías web.
3. **Riesgo y Vulnerabilidades:** Análisis de certificados SSL, listas negras (DNSBL), SPF/DMARC/DKIM, verificación de brechas en correos.
4. **Reconocimiento de Contenido:** Extracción de `robots.txt` y `sitemap.xml`, captura automática de sitio con Playwright.
5. **Cálculo de Riesgo:** Algoritmo ponderado (0 a 100) según hallazgos críticos, advertencias e información general.

---

## 📁 6. Estructura del Código Fuente

```text
/osint-analyzer/
├── docker-compose.yml          # Orquestación de servicios (db, backend, frontend)
├── .env.example                # Plantilla de variables de entorno
├── README.md                   # Esta documentación
│
├── backend/
│   ├── Dockerfile              # Python 3.11-slim + Playwright dependencies
│   ├── requirements.txt         # FastAPI, pydantic, dnspython, python-whois, reportlab, etc.
│   └── app/
│       ├── main.py             # Rutas API FastAPI y controladores
│       ├── models.py           # Modelos Pydantic de datos
│       ├── database.py         # Conexión SQLAlchemy y motor de caché
│       └── osint_modules.py    # Lógica de las funciones de análisis OSINT
│
└── frontend/
    ├── Dockerfile              # Build Node 20 + Nginx ligero
    ├── package.json            # React 18, Vite, Tailwind CSS, Lucide React
    ├── nginx/
    │   └── nginx.conf          # Configuración proxy del frontend a backend
    └── src/
        ├── App.jsx             # Dashboard principal
        ├── api.js              # Cliente Fetch API
        └── components/         # Componentes modulares de UI
```

---

## 🛠️ 7. Guía de Despliegue Rápido

### A. Requisitos Previos
* Docker y Docker Compose (o Docker Desktop en local).
* Git.

### B. Instalación y Ejecución
```bash
# 1. Clonar el repositorio
git clone https://github.com/<tu_usuario>/osint-analyzer.git
cd osint-analyzer

# 2. Configurar variables de entorno
cp .env.example .env
# (Edita el archivo .env con contraseñas seguras para la base de datos)

# 3. Construir e iniciar contenedores en segundo plano
docker-compose up --build -d

# 4. Verificar que los contenedores estén corriendo correctamente
docker-compose ps
```

### C. Mantenimiento y Troubleshooting
```bash
# Ver logs en tiempo real del Backend (útil para ver progreso de escaneos)
docker-compose logs -f backend

# Ver logs del Frontend
docker-compose logs -f frontend

# Reiniciar servicios si algún módulo (como Playwright) se bloquea
docker-compose restart