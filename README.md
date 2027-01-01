# CodexBD (`v2.1`)

Zero-dependency Python 3 OSINT & Recon CLI HUD for **Termux**, featuring a tree-style command menu, TrueColor accents, centered multi-stage boot animations, and a futuristic exit dialog.

- **Developer:** Khokon Talukdar
- **Brand:** CodexBD
- **Contact:** https://www.facebook.com/Khokon.talukder.2026
- **License:** MIT
- **Runtime:** Pure Python 3 standard library (no external `pip` packages required)

## Modules (`00`–`11`)

- `01` `/phone` — Phone number normalization & region check
- `02` `/email` — Email syntax validation, DNS lookup & SHA-256 preview
- `03` `/dns` — Host/IP resolution & PTR lookup
- `04` `/handle` — Handle availability check (GitHub / GitLab)
- `05` `/web` — HTTP/HTTPS header recon & response timing
- `06` `/ptr` — Reverse PTR lookup
- `07` `/tls` — TLS version, cipher & certificate expiry inspection
- `08` `/ioc` — File/text SHA-256 hash & IP/URL IOC extraction
- `09` `/batch` — Batch host DNS & port `443` reachability check
- `10` `/hist` — Local operation history (`~/.codexbd/history.jsonl`)
- `11` `/cfg` — Timeout & history logging settings (`~/.codexbd/config.json`)
- `00` `/exit` — Futuristic exit dialog (waits for `ENTER`)

## Quick Start (Termux)

```bash
pkg update && pkg install -y python curl
curl -fsSL [https://raw.githubusercontent.com/codexbd04/codexbd/main/codexbd.py](https://raw.githubusercontent.com/codexbd04/codexbd/main/codexbd.py) -o ~/codexbd.py
chmod +x ~/codexbd.py
python3 ~/codexbd.py
