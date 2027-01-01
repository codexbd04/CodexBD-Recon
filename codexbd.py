
---

## 3. `codexbd.py`

```python
#!/usr/bin/env python3
import datetime
import hashlib
import http.client
import json
import os
import re
import shutil
import socket
import ssl
import sys
import time
import unicodedata
import urllib.parse

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"


def fg(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"


def bg(r, g, b):
    return f"\033[48;2;{r};{g};{b}m"


NEON_CYAN = fg(0, 240, 255)
NEON_GREEN = fg(0, 255, 163)
NEON_RED = fg(255, 48, 92)
NEON_GOLD = fg(255, 210, 63)
NEON_VIOLET = fg(168, 85, 247)
NEON_ICE = fg(224, 242, 254)
STEEL = fg(148, 163, 184)
HUD_BG = bg(12, 22, 38)
CHIP_BG = bg(18, 32, 54)
EXIT_BG = bg(8, 14, 28)

BRAND_TITLE = "CodexBD"
BRAND_MARK = "◈ CodexBD ◈"
AUTHOR_NAME = "Khokon Talukdar"
VERSION = "v2.1"

BASE_DIR = os.path.expanduser("~/.codexbd")
HISTORY_FILE = os.path.join(BASE_DIR, "history.jsonl")
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

ASCII_LOGO = [
    " ██████╗ ██████╗ ██████╗ ███████╗██╗  ██╗    ██████╗ ██████╗ ",
    "██╔════╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝    ██╔══██╗██╔══██╗",
    "██║     ██║   ██║██║  ██║█████╗   ╚███╔╝     ██████╔╝██║  ██║",
    "██║     ██║   ██║██║  ██║██╔══╝   ██╔██╗     ██╔══██╗██║  ██║",
    "╚██████╗╚██████╔╝██████╔╝███████╗██╔╝ ██╗    ██████╔╝██████╔╝",
    " ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝    ╚═════╝ ╚═════╝ ",
]

SCIFI_EXIT_LOGO = [
    "┌─┐┌─┐┌┬┐┌─┐═╗ ╦  ╔╗ ╔╦╗",
    "│  │ │ │││╣ ╔╩╦╝  ╠╩╗ ║║",
    "└─┘└─┘─┴┘└─┘╩ ╚═  ╚═╝═╩╝",
]


def ensure_storage():
    os.makedirs(BASE_DIR, exist_ok=True)
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"timeout": 8, "user_agent": "CodexBD/2.1 (Termux)", "save_history": True},
                f,
                indent=2,
            )
    if not os.path.exists(HISTORY_FILE):
        open(HISTORY_FILE, "a", encoding="utf-8").close()


def load_config():
    ensure_storage()
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"timeout": 8, "user_agent": "CodexBD/2.1", "save_history": True}


def save_config(cfg):
    ensure_storage()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def log_operation(op_name, target, summary):
    cfg = load_config()
    if not cfg.get("save_history", True):
        return
    entry = {
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "operation": op_name,
        "target": target,
        "summary": summary,
    }
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def clear_screen():
    sys.stdout.write("\033[?25l\033[3J\033[2J\033[H")
    sys.stdout.flush()


def show_cursor():
    sys.stdout.write("\033[?25h")
    sys.stdout.flush()


def strip_ansi(s):
    return re.sub(r"\033\[[0-9;]*m", "", s)


def disp_width(s):
    plain = strip_ansi(s)
    w = 0
    for ch in plain:
        if unicodedata.combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            w += 2
        else:
            w += 1
    return w


def center_line(text, cols):
    pad = max(0, (cols - disp_width(text)) // 2)
    return (" " * pad) + text


def render_centered_block(lines, cols, rows):
    clear_screen()
    top_pad = max(0, (rows - len(lines)) // 2)
    if top_pad:
        sys.stdout.write("\n" * top_pad)
    for line in lines:
        sys.stdout.write(center_line(line, cols) + "\n")
    sys.stdout.flush()


def boot_animation():
    cols, rows = shutil.get_terminal_size((64, 28))
    mark_cyan = f"{BOLD}{NEON_CYAN}{BRAND_MARK}{RESET}"
    mark_violet = f"{BOLD}{NEON_VIOLET}{BRAND_MARK}{RESET}"
    mark_green = f"{BOLD}{NEON_GREEN}{BRAND_MARK}{RESET}"
    mark_gold = f"{BOLD}{NEON_GOLD}{BRAND_MARK}{RESET}"

    total = 24
    for i in range(total + 1):
        pct = int((i / total) * 100)
        bar = f"{NEON_GREEN}{'█' * i}{DIM}{STEEL}{'░' * (total - i)}{RESET}"
        render_centered_block(
            [mark_cyan, "", f"{NEON_CYAN}[{bar}{NEON_CYAN}] {BOLD}{NEON_GOLD}{pct:3d}%{RESET}"],
            cols,
            rows,
        )
        time.sleep(0.03)
    time.sleep(0.18)

    ring = ["    ●    ", "  ●   ●  ", "●   ◎   ●", "  ●   ●  ", "    ●    "]
    for step in range(8):
        active = step % len(ring)
        block = [mark_violet, ""]
        for idx, pt in enumerate(ring):
            col = NEON_GOLD if idx == active else (NEON_CYAN if idx == 2 else DIM + STEEL)
            block.append(f"{BOLD}{col}{pt}{RESET}")
        render_centered_block(block, cols, rows)
        time.sleep(0.055)
    time.sleep(0.18)

    steps = 6
    for lvl in range(1, steps + 1):
        block = [mark_green, ""]
        for r in range(steps - 1, -1, -1):
            row = [
                f"{BOLD}{NEON_CYAN if c < 3 else NEON_GOLD}██{RESET}"
                if (c < lvl and (steps - 1 - c) <= r)
                else "  "
                for c in range(steps)
            ]
            block.append(" ".join(row))
        render_centered_block(block, cols, rows)
        time.sleep(0.07)
    time.sleep(0.18)

    sweep = ["|  ", " / ", "  -", "  \\", "  |"]
    for step in range(8):
        s = sweep[step % len(sweep)]
        render_centered_block(
            [mark_cyan, "", f"{NEON_VIOLET}(({NEON_GREEN}{s}{NEON_VIOLET})){RESET}"],
            cols,
            rows,
        )
        time.sleep(0.055)
    time.sleep(0.18)

    waves = ["▁", "▃", "▅", "▇", "█", "▇", "▅", "▃"]
    for step in range(8):
        line = " ".join(
            f"{NEON_GOLD if (i + step) % 2 == 0 else NEON_CYAN}{waves[(i + step) % len(waves)]}{RESET}"
            for i in range(9)
        )
        render_centered_block([mark_gold, "", line], cols, rows)
        time.sleep(0.055)
    time.sleep(0.18)

    diamonds = ["◇", "◈", "◆", "◈"]
    for step in range(8):
        d = diamonds[step % len(diamonds)]
        render_centered_block(
            [mark_violet, "", f"{NEON_RED}◄{RESET} {BOLD}{NEON_CYAN}{d} {d} {d}{RESET} {NEON_RED}►{RESET}"],
            cols,
            rows,
        )
        time.sleep(0.055)
    time.sleep(0.18)

    bits = ["10110", "01001", "11010", "00111", "10101", "11100"]
    for step in range(7):
        seg = " ".join(
            f"{NEON_GREEN if (i <= step) else DIM + STEEL}{bits[i]}{RESET}"
            for i in range(len(bits))
        )
        render_centered_block([mark_green, "", seg], cols, rows)
        time.sleep(0.06)
    time.sleep(0.22)
    show_cursor()


def _draw_exit_frame(pulse=0, waiting=False):
    cols, _ = shutil.get_terminal_size((64, 28))
    banner_w = max(disp_width(x) for x in SCIFI_EXIT_LOGO)
    msg = f"THANKS FOR USING {BRAND_TITLE} TOOLS"
    inner = max(banner_w + 10, disp_width(msg) + 10, 46)
    inner = min(inner, max(38, cols - 4))
    edge = NEON_CYAN if pulse % 2 == 0 else NEON_VIOLET
    scan = "═" * (inner // 2 - 2)

    def row_box(content):
        w = disp_width(content)
        if w > inner:
            plain = strip_ansi(content)[:inner]
            content = plain
            w = len(plain)
        pad = inner - w
        left = pad // 2
        right = pad - left
        return f"{edge}║{EXIT_BG}{' ' * left}{content}{' ' * right}{RESET}{edge}║{RESET}"

    clear_screen()
    print(center_line(f"{NEON_VIOLET}// {NEON_CYAN}⟡{scan}⟡{NEON_VIOLET} //", cols))
    print(center_line(f"{edge}╔{'═' * inner}╗{RESET}", cols))
    print(center_line(row_box(""), cols))
    for idx, line in enumerate(SCIFI_EXIT_LOGO):
        col = fg(0, 240, 255) if idx == 0 else (fg(168, 85, 247) if idx == 1 else fg(0, 255, 163))
        print(center_line(row_box(f"{BOLD}{col}{line}{RESET}"), cols))
    print(center_line(row_box(""), cols))
    print(center_line(row_box(f"{BOLD}{NEON_ICE}{msg}{RESET}"), cols))
    print(
        center_line(
            row_box(
                f"{NEON_GOLD}DEV{RESET} {STEEL}::{RESET} {BOLD}{NEON_GREEN}{AUTHOR_NAME}{RESET}  "
                f"{NEON_VIOLET}◈{RESET}  {NEON_CYAN}{VERSION}{RESET}"
            ),
            cols,
        )
    )
    print(center_line(row_box(""), cols))
    print(center_line(f"{edge}╚{'═' * inner}╝{RESET}", cols))
    print(center_line(f"{NEON_VIOLET}\\\\ {NEON_GOLD}◈{scan}◈{NEON_VIOLET} \\\\\n", cols))
    if waiting:
        show_cursor()
        print(center_line(f"{BOLD}{NEON_GOLD}[ PRESS ENTER TO EXIT ]{RESET}", cols))
    sys.stdout.flush()


def render_exit_dialog():
    for pulse in range(3):
        _draw_exit_frame(pulse=pulse, waiting=False)
        time.sleep(0.22)
    while True:
        _draw_exit_frame(pulse=0, waiting=True)
        try:
            input()
            break
        except KeyboardInterrupt:
            continue
        except EOFError:
            break
    clear_screen()
    show_cursor()


def prompt_input(label):
    try:
        show_cursor()
        print(
            f"{NEON_CYAN}╔═[{RESET}{BOLD}{NEON_GOLD}codexbd@hud{RESET}"
            f"{NEON_CYAN}]═[{RESET}{NEON_GREEN}11 MODULES{RESET}{NEON_CYAN}]{RESET}"
        )
        return input(
            f"{NEON_CYAN}╚═▶{RESET} {BOLD}{NEON_GOLD}{label}{RESET} {NEON_GREEN}◈{RESET} "
        ).strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def pause_return():
    print()
    prompt_input("PRESS ENTER TO RETURN")


def normalize_host(v):
    v = v.strip()
    if v.startswith(("http://", "https://")):
        v = urllib.parse.urlparse(v).hostname or v
    return v.strip("/")


def normalize_url(v):
    v = v.strip()
    return v if v.startswith(("http://", "https://")) else "https://" + v


def render_header():
    cols, _ = shutil.get_terminal_size((64, 28))
    w = max(54, min(cols - 2, 62))
    inner = w - 2
    print(center_line(f"{NEON_CYAN}◢{'═' * inner}◣{RESET}", cols))
    print(center_line(f"{NEON_VIOLET}│{HUD_BG}{' ' * inner}{RESET}{NEON_VIOLET}│{RESET}", cols))
    for idx, line in enumerate(ASCII_LOGO):
        ratio = idx / max(1, len(ASCII_LOGO) - 1)
        r = int(255 * (1 - ratio * 0.35))
        g = int(48 + ratio * 195)
        b = int(92 + ratio * 163)
        txt = line[:inner]
        pad = max(0, inner - disp_width(txt))
        l = pad // 2
        row = f"{NEON_CYAN}│{HUD_BG}{BOLD}{fg(r, g, b)}{' ' * l}{txt}{' ' * (pad - l)}{RESET}{NEON_CYAN}│{RESET}"
        print(center_line(row, cols))
    title_badge = f"{CHIP_BG}{BOLD}{NEON_CYAN} ◈ {BRAND_MARK} // RECON HUD ◈ {RESET}"
    pad_t = max(0, inner - disp_width(title_badge))
    lt = pad_t // 2
    print(center_line(f"{NEON_CYAN}│{HUD_BG}{' ' * lt}{title_badge}{' ' * (pad_t - lt)}{RESET}{NEON_CYAN}│{RESET}", cols))
    meta = (
        f"{NEON_GOLD}DEV{RESET} {STEEL}:{RESET} {BOLD}{NEON_ICE}{AUTHOR_NAME}{RESET}  "
        f"{NEON_VIOLET}◈{RESET}  {NEON_GREEN}VER{RESET} {STEEL}:{RESET} {BOLD}{NEON_CYAN}{VERSION}{RESET}"
    )
    pad = max(0, inner - disp_width(meta))
    l = pad // 2
    print(center_line(f"{NEON_CYAN}│{HUD_BG}{' ' * l}{meta}{' ' * (pad - l)}{RESET}{NEON_CYAN}│{RESET}", cols))
    print(center_line(f"{NEON_CYAN}◥{'═' * inner}◤{RESET}", cols))


def render_hud_menu():
    cols, _ = shutil.get_terminal_size((64, 28))
    entries = [
        ("01", "TEL", "/phone", "Phone Format"),
        ("02", "MSG", "/email", "Email Intel"),
        ("03", "DNS", "/dns", "IP & DNS"),
        ("04", "USR", "/handle", "Handle Check"),
        ("05", "NET", "/web", "Header Recon"),
        ("06", "PTR", "/ptr", "Reverse PTR"),
        ("07", "TLS", "/tls", "Cert Inspect"),
        ("08", "IOC", "/ioc", "IOC Scanner"),
        ("09", "BAT", "/batch", "Batch Hosts"),
        ("10", "LOG", "/hist", "Op History"),
        ("11", "CFG", "/cfg", "Settings"),
        ("00", "OUT", "/exit", "Exit HUD"),
    ]
    n = len(entries)
    mid = n // 2
    print()
    for i, (code, tag, path, label) in enumerate(entries):
        is_exit = code == "00"
        rail = (
            f"{BOLD}{NEON_GOLD}/{RESET}"
            if i == mid
            else (f"{NEON_CYAN}│{RESET}" if i < mid else f"{DIM}{NEON_VIOLET}│{RESET}")
        )
        link = (
            f"{NEON_CYAN}╭─▸{RESET}"
            if i == 0
            else (f"{NEON_RED}╰─▸{RESET}" if is_exit else f"{NEON_CYAN}├─▸{RESET}")
        )
        edge = NEON_RED if is_exit else NEON_CYAN
        tag_c = NEON_RED if is_exit else NEON_GREEN
        chip = (
            f"{CHIP_BG}{edge}⟨{RESET}{BOLD}{tag_c} {tag} {RESET}"
            f"{edge}│{RESET}{BOLD}{NEON_ICE} {label:<13}{RESET}{edge}⟩{RESET}"
        )
        line = f"{rail} {link} {BOLD}{NEON_GOLD}[{code}]{RESET} {BOLD}{edge}{path:<8}{RESET} {chip}"
        print(center_line(line, cols))
    print()


def op_phone_analyzer():
    raw = prompt_input("PHONE (+88017...)")
    if not raw:
        return
    clean = re.sub(r"[^\d]", "", raw)
    region = (
        "Bangladesh (+880)"
        if clean.startswith("880")
        else ("India (+91)" if clean.startswith("91") else "Unknown")
    )
    print(
        f"\n{NEON_CYAN}Normalized:{RESET} +{clean}\n"
        f"{NEON_CYAN}Region    :{RESET} {region}\n"
        f"{NEON_CYAN}Digits    :{RESET} {len(clean)}"
    )
    log_operation("PHONE", raw, f"len={len(clean)}")
    pause_return()


def op_email_intel():
    email = prompt_input("EMAIL").lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        print(f"{NEON_RED}[!] Invalid format.{RESET}")
        pause_return()
        return
    local, domain = email.split("@", 1)
    try:
        addrs = sorted({i[4][0] for i in socket.getaddrinfo(domain, None)})
    except Exception as e:
        addrs = [str(e)]
    digest = hashlib.sha256(email.encode()).hexdigest()[:16]
    print(
        f"\n{NEON_CYAN}User  :{RESET} {local}\n"
        f"{NEON_CYAN}Domain:{RESET} {domain}\n"
        f"{NEON_CYAN}DNS   :{RESET} {', '.join(addrs)}\n"
        f"{NEON_CYAN}SHA-16:{RESET} {digest}"
    )
    log_operation("EMAIL", email, f"dns={len(addrs)}")
    pause_return()


def op_ip_dns():
    t = normalize_host(prompt_input("HOST / IP"))
    if not t:
        return
    try:
        ips = sorted({i[4][0] for i in socket.getaddrinfo(t, None)})
        print(f"\n{NEON_GREEN}IPs:{RESET} " + ", ".join(ips))
        try:
            ptr = socket.gethostbyaddr(ips[0])[0]
        except Exception:
            ptr = "N/A"
        print(f"{NEON_CYAN}PTR:{RESET} {ptr}")
        log_operation("DNS", t, ", ".join(ips[:3]))
    except Exception as e:
        print(f"{NEON_RED}[!] {e}{RESET}")
    pause_return()


def op_handle_checker():
    h = prompt_input("HANDLE").lstrip("@")
    if not h:
        return
    cfg = load_config()
    print()
    for name, host, path in [("GitHub", "github.com", f"/{h}"), ("GitLab", "gitlab.com", f"/{h}")]:
        try:
            c = http.client.HTTPSConnection(host, 443, timeout=cfg.get("timeout", 8))
            c.request("HEAD", path, headers={"User-Agent": cfg.get("user_agent", "CodexBD")})
            r = c.getresponse()
            print(f"  {NEON_GREEN}[{r.status}]{RESET} {name}: https://{host}{path}")
            c.close()
        except Exception as e:
            print(f"  {NEON_RED}[ERR]{RESET} {name}: {e}")
    log_operation("HANDLE", h, "done")
    pause_return()


def op_web_recon():
    url = normalize_url(prompt_input("URL / DOMAIN"))
    cfg = load_config()
    p = urllib.parse.urlparse(url)
    cls = http.client.HTTPSConnection if p.scheme == "https" else http.client.HTTPConnection
    try:
        t0 = time.time()
        c = cls(p.hostname, p.port or (443 if p.scheme == "https" else 80), timeout=cfg.get("timeout", 8))
        c.request("HEAD", p.path or "/", headers={"Host": p.netloc, "User-Agent": cfg.get("user_agent", "CodexBD")})
        r = c.getresponse()
        print(f"\n{NEON_GREEN}Status:{RESET} {r.status} {r.reason} ({(time.time() - t0) * 1000:.1f} ms)")
        for k, v in r.getheaders():
            if k.lower() in ("server", "content-type", "strict-transport-security", "x-frame-options", "location"):
                print(f"  {NEON_CYAN}{k}:{RESET} {v}")
        c.close()
        log_operation("WEB", url, f"status={r.status}")
    except Exception as e:
        print(f"{NEON_RED}[!] {e}{RESET}")
    pause_return()


def op_reverse_ptr():
    ip = prompt_input("IP")
    if not ip:
        return
    try:
        host = socket.gethostbyaddr(ip)[0]
        print(f"\n{NEON_GREEN}PTR:{RESET} {host}")
        log_operation("PTR", ip, host)
    except Exception as e:
        print(f"{NEON_RED}[!] {e}{RESET}")
    pause_return()


def op_tls_inspect():
    host = normalize_host(prompt_input("HOST"))
    if not host:
        return
    cfg = load_config()
    try:
        with socket.create_connection((host, 443), timeout=cfg.get("timeout", 8)) as s:
            with ssl.create_default_context().wrap_socket(s, server_hostname=host) as ss:
                cert = ss.getpeercert()
                print(
                    f"\n{NEON_GREEN}TLS   :{RESET} {ss.version()}\n"
                    f"{NEON_CYAN}Cipher:{RESET} {ss.cipher()}\n"
                    f"{NEON_CYAN}Expiry:{RESET} {cert.get('notAfter', 'N/A')}"
                )
                log_operation("TLS", host, ss.version() or "OK")
    except Exception as e:
        print(f"{NEON_RED}[!] {e}{RESET}")
    pause_return()


def op_ioc_scanner():
    src = prompt_input("FILE OR TEXT")
    if not src:
        return
    if os.path.isfile(src):
        with open(src, "rb") as f:
            data = f.read()
        text = data.decode("utf-8", errors="ignore")
        print(f"\n{NEON_CYAN}SHA-256:{RESET} {hashlib.sha256(data).hexdigest()}")
    else:
        text = src
        print(f"\n{NEON_CYAN}SHA-256:{RESET} {hashlib.sha256(text.encode()).hexdigest()}")
    ips = sorted(set(re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", text)))
    urls = sorted(set(re.findall(r"https?://[^\s<>'\"]+", text)))
    print(
        f"{NEON_GOLD}IPs :{RESET} {', '.join(ips[:10]) or 'None'}\n"
        f"{NEON_GOLD}URLs:{RESET} {', '.join(urls[:10]) or 'None'}"
    )
    log_operation("IOC", src[:40], f"ip={len(ips)},url={len(urls)}")
    pause_return()


def op_batch_ops():
    hosts = [normalize_host(x) for x in prompt_input("HOSTS (comma)").split(",") if x.strip()]
    if not hosts:
        return
    cfg = load_config()
    print()
    for h in hosts:
        try:
            ip = socket.gethostbyname(h)
            with socket.create_connection((ip, 443), timeout=min(4, cfg.get("timeout", 8))):
                print(f"  {NEON_GREEN}[443 OPEN]{RESET} {h} -> {ip}")
        except Exception:
            print(f"  {NEON_RED}[UNREACH ]{RESET} {h}")
    log_operation("BATCH", f"{len(hosts)} hosts", "done")
    pause_return()


def op_history():
    ensure_storage()
    with open(HISTORY_FILE, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    print(f"\n{BOLD}{NEON_CYAN}History ({len(lines)}):{RESET}")
    for line in lines[-15:]:
        try:
            r = json.loads(line)
            print(
                f"  {DIM}{r.get('time')}{RESET} | {NEON_GOLD}{r.get('operation')}{RESET} | "
                f"{r.get('target')} -> {NEON_GREEN}{r.get('summary')}{RESET}"
            )
        except Exception:
            pass
    pause_return()


def op_settings():
    cfg = load_config()
    t = prompt_input(f"TIMEOUT [{cfg.get('timeout', 8)}]")
    if t.isdigit():
        cfg["timeout"] = max(2, min(30, int(t)))
    h = prompt_input("SAVE HISTORY y/n").lower()
    if h in ("y", "n"):
        cfg["save_history"] = h == "y"
    save_config(cfg)
    print(f"{NEON_GREEN}[+] Saved.{RESET}")
    pause_return()


def main():
    ensure_storage()
    boot_animation()
    actions = {
        "1": op_phone_analyzer, "01": op_phone_analyzer,
        "2": op_email_intel, "02": op_email_intel,
        "3": op_ip_dns, "03": op_ip_dns,
        "4": op_handle_checker, "04": op_handle_checker,
        "5": op_web_recon, "05": op_web_recon,
        "6": op_reverse_ptr, "06": op_reverse_ptr,
        "7": op_tls_inspect, "07": op_tls_inspect,
        "8": op_ioc_scanner, "08": op_ioc_scanner,
        "9": op_batch_ops, "09": op_batch_ops,
        "10": op_history, "11": op_settings,
    }
    while True:
        clear_screen()
        render_header()
        render_hud_menu()
        ch = prompt_input("SELECT (00-11)")
        if ch in ("0", "00"):
            render_exit_dialog()
            break
        fn = actions.get(ch)
        if fn:
            fn()
        else:
            print(f"{NEON_RED}[!] Invalid.{RESET}")
            time.sleep(0.6)


if __name__ == "__main__":
    try:
        main()
    finally:
        show_cursor()
