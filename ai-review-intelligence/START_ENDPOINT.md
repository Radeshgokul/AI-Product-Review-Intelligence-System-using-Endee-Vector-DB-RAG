# ⚠️ REQUIRED: Start Endee Server First

**The project cannot run without Endee server running on port 8080.**

## Quick Start Options

### Option 1: Docker (Recommended for Windows)

If you have Docker installed:

```powershell
docker run -p 8080:8080 -v endee-data:/data --name endee-server endeeio/endee-server:latest
```

### Option 2: Docker Compose

Create `docker-compose.yml` in the project root:

```yaml
services:
  endee:
    image: endeeio/endee-server:latest
    container_name: endee-server
    ports:
      - "8080:8080"
    environment:
      NDD_NUM_THREADS: 0
    volumes:
      - endee-data:/data
    restart: unless-stopped

volumes:
  endee-data:
```

Then run:
```powershell
docker compose up -d
```

### Option 3: WSL2 (Windows Subsystem for Linux)

If you have WSL2 installed, you can build Endee from source:

```bash
# In WSL2 terminal
git clone https://github.com/EndeeLabs/endee.git
cd endee
./install.sh --release --avx2
mkdir -p ./data
export NDD_DATA_DIR=$(pwd)/data
./build/ndd-avx2
```

## Verify Endee is Running

Test the connection:
```powershell
curl http://localhost:8080/api/v1/index/list
```

Or in browser: http://localhost:8080/api/v1/index/list

## Then Run the Project

Once Endee is running:

1. **Ingest data:**
   ```powershell
   python ingest_to_endee.py
   ```

2. **Start the app:**
   ```powershell
   streamlit run app.py
   ```

## Current Status

❌ **Endee server is NOT running**
- The project requires Endee server on port 8080
- Please start Endee server using one of the methods above
- See SETUP_ENDPOINT.md for detailed instructions
