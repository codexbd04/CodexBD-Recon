<div align="center">

# ◈ CodexBD-Recon (`v2.1`) ◈

**Zero-dependency Python 3 OSINT & Recon CLI HUD for Termux by Khokon Talukdar**

[![GitHub Repo](https://img.shields.io/badge/Repo-codexbd04%2FCodexBD--Recon-00F0FF?style=for-the-badge&logo=github&logoColor=white)](https://github.com/codexbd04/CodexBD-Recon)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux-000000?style=for-the-badge&logo=gnu-bash&logoColor=00FFA3)](https://termux.dev/)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Stdlib%20Only)-FF2D5C?style=for-the-badge)](https://docs.python.org/3/library/)
[![License](https://img.shields.io/badge/License-MIT-A855F7?style=for-the-badge)](./LICENSE)
[![Branch](https://img.shields.io/badge/Branch-main-FFD23F?style=for-the-badge)](https://github.com/codexbd04/CodexBD-Recon/tree/main)

**Developer:** Khokon Talukdar · **Brand:** CodexBD · **Contact:** [Facebook](https://www.facebook.com/Khokon.talukder.2026)

</div>

---

## ⚡ One-Command Install & Run (Termux)

Paste and run this single command in **Termux** to install all required packages/dependencies (`python`, `curl`, `ca-certificates`, `openssl`), fetch `codexbd.py`, and launch the HUD immediately:

```bash
pkg update -y && pkg install -y python curl ca-certificates openssl && curl -fsSL https://raw.githubusercontent.com/codexbd04/CodexBD-Recon/main/codexbd.py https://raw.githubusercontent.com/codexbd04/CodexBD-Recon/main/codexbd.py -o ~/codexbd.py && chmod +x ~/codexbd.py && python3 ~/codexbd.py
