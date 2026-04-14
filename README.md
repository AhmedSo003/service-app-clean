# service-app-clean

Clean starter repository for the **service VM**.

## What it contains

- `app-dev`: internal DEV portal
- `app-rh`: internal RH portal
- one PostgreSQL database per application
- Docker Compose setup ready for the service VM
- authentication based on headers passed by Pomerium

## Project flow

- direct app URLs on the service VM:
  - `http://SERVICE_VM_IP:5001` → DEV app
  - `http://SERVICE_VM_IP:5002` → RH app
- protected URLs through the ZTNA VM:
  - `http://dev.ztna.lab`
  - `http://rh.ztna.lab`

## Start

```bash
cp .env.example .env
docker compose up -d --build
```

## Test from the service VM

```bash
curl http://localhost:5001/health
curl http://localhost:5002/health
```

## Important

In normal mode, the applications expect Pomerium headers.

If you want to test the applications **directly** without going through Pomerium, set:

- `DEV_ALLOW_LOCAL_AUTH_FALLBACK=true`
- `RH_ALLOW_LOCAL_AUTH_FALLBACK=true`

Then restart:

```bash
docker compose up -d --build
```

## Recommended firewall on the service VM

Allow only the ZTNA VM to reach ports `5001` and `5002`.

Example with UFW:

```bash
sudo ufw allow from ZTNA_VM_IP to any port 5001 proto tcp
sudo ufw allow from ZTNA_VM_IP to any port 5002 proto tcp
sudo ufw deny 5001/tcp
sudo ufw deny 5002/tcp
```
