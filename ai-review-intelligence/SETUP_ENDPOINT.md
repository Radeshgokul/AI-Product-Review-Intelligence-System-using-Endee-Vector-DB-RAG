# Endee Server Setup (REQUIRED)

This project **requires** Endee server to be running. There is no fallback.

## Quick Start with Docker (Easiest)

### Option 1: Docker Run
```bash
docker run -p 8080:8080 -v endee-data:/data --name endee-server endeeio/endee-server:latest
```

### Option 2: Docker Compose
Create `docker-compose.yml`:
```yaml
services:
  endee:
    image: endeeio/endee-server:latest
    container_name: endee-server
    ports:
      - "8080:8080"
    environment:
      NDD_NUM_THREADS: 0
      NDD_AUTH_TOKEN: ""  # Optional: set for authentication
    volumes:
      - endee-data:/data
    restart: unless-stopped

volumes:
  endee-data:
```

Then run:
```bash
docker compose up -d
```

## Verify Endee is Running

Test the connection:
```bash
curl http://localhost:8080/api/v1/index/list
```

If you see a response (even empty `[]`), Endee is running correctly.

## Build from Source (Advanced)

If you prefer to build Endee from source:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/EndeeLabs/endee.git
   cd endee
   ```

2. **Build for your system:**
   ```bash
   # For x86_64 (Intel/AMD)
   ./install.sh --release --avx2
   
   # For Apple Silicon (M1/M2/M3)
   ./install.sh --release --neon
   
   # For servers with AVX512
   ./install.sh --release --avx512
   ```

3. **Run the server:**
   ```bash
   mkdir -p ./data
   export NDD_DATA_DIR=$(pwd)/data
   ./build/ndd-avx2  # or ndd-neon, ndd-avx512, etc.
   ```

## Important Notes

- **Endee server must be running** before running `ingest_to_endee.py` or `app.py`
- Default port is **8080** (change via environment variables if needed)
- Data is persisted in the `/data` volume (Docker) or `NDD_DATA_DIR` (source build)
- The application will **fail** if Endee server is not accessible

## Troubleshooting

**Error: "Connection refused"**
- Endee server is not running
- Start the server using one of the methods above
- Check if port 8080 is already in use: `netstat -an | grep 8080`

**Error: "Cannot connect to Endee server"**
- Verify server is running: `curl http://localhost:8080/api/v1/index/list`
- Check firewall settings
- Ensure Docker container is running: `docker ps`

**For more details, see:** https://github.com/EndeeLabs/endee
