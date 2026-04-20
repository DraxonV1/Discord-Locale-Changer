#!/usr/bin/env python3
"""
Discord Token Language/Locale Changer
Accepts tokens in format: token OR email:password:token
Patches the /users/@me/settings endpoint with target locale.
"""
import easygradients as eg
import base64
import json
import time
import uuid
import sys
import os
import random
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from curl_cffi.requests import Session

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"
LOCK = threading.Lock()

class C:
    DG = "\033[38;5;238m"
    WH = "\033[38;5;255m"
    RS = "\033[0m"

    COLORS = {
        "SUCCESS":  "\033[38;5;46m",
        "CHANGED":  "\033[38;5;46m",
        "SAVE":     "\033[38;5;46m",
        "ERROR":    "\033[38;5;196m",
        "FAIL":     "\033[38;5;196m",
        "WARN":     "\033[38;5;226m",
        "INFO":     "\033[38;5;51m",
        "ADDING":   "\033[38;5;51m",
        "REQUEST":  "\033[38;5;201m",
        "AUTH":     "\033[38;5;87m",
        "DEBUG":    "\033[38;5;245m",
        "DONE":     "\033[38;5;46m",
    }

    @staticmethod
    def log(stamp, msg, **kwargs):
        ts = time.strftime("%H:%M:%S")
        clr = C.COLORS.get(stamp.upper(), C.WH)
        dg = C.DG
        wh = C.WH
        rst = C.RS

        parts = []
        for k, v in kwargs.items():
            parts.append(f"{wh}{k}: {dg}[{clr}{v}{dg}]{rst}")

        detail = f" {dg}|{rst} ".join(parts) if parts else ""
        line = f"{wh}{ts} {dg}»{rst} {clr}{stamp:<8}{rst}{dg}•{rst} {wh}{msg}{rst}"
        if detail:
            line += f" {dg}|{rst} {detail}"
        with LOCK:
            print(line)

def bannerprint():
    banner = """    ████▄   ▄▄▄▄   ▄▄▄  ▄▄ ▄▄  ▄▄▄  ▄▄  ▄▄
    ██  ██ ██▄█▄ ██▀██ ▀█▄█▀ ██▀██ ███▄██
    ████▀  ██ ██ ██▀██ ██ ██ ▀███▀ ██ ▀██
    """
    print(eg.gradient(banner, ["#00f5a0", "#00ebbe", "#00d9f5"]))
    print()

    print(f"    {eg.gradient('◆', ['#00f5a0', '#00ebbe'])} TOKEN LANGUAGE/LOCALE CHANGER \033[90mv1.7\033[0m")
    print(f"    {eg.gradient('◆', ['#00ebbe', '#00d9f5'])} Supports: \033[97mtoken OR email:pass:token\033[0m")
    print(f"    {eg.gradient('◆', ['#00d9f5', '#00f5a0'])} Made by @DraxonV1")
    print()
    
def super_props():
    p = {"os":"Windows","browser":"Chrome","device":"","system_locale":"en-US","has_client_mods":False,"browser_user_agent":UA,"browser_version":"146.0.0.0","os_version":"10","referrer":"","referring_domain":"","referrer_current":"","referring_domain_current":"","release_channel":"stable","client_build_number":519006,"client_event_source":None,"client_launch_id":str(uuid.uuid4()),"launch_signature":str(uuid.uuid4()),"client_heartbeat_session_id":str(uuid.uuid4()),"client_app_state":"focused"}
    return base64.b64encode(json.dumps(p, separators=(",", ":")).encode()).decode()

def headers(token):
    h = {"Authorization":token,"Content-Type":"application/json","User-Agent":UA,"X-Super-Properties":super_props(),"X-Discord-Locale":"en-US","X-Discord-Timezone":"Asia/Calcutta","X-Debug-Options":"bugReporterEnabled","Referer":"https://discord.com/channels/@me","Origin":"https://discord.com"}
    return h

def cj(obj):
    return json.dumps(obj, separators=(",", ":"))

def load_proxies():
    if not os.path.exists("proxies.txt"):
        return []
    with open("proxies.txt") as f:
        lines = [l.strip() for l in f if l.strip()]
    proxies = []
    for line in lines:
        if "://" not in line:
            line = "http://" + line
        proxies.append(line)
    return proxies

def get_proxy(proxies):
    if not proxies:
        return None
    return random.choice(proxies)

def get_error_detail(response):
    try:
        data = response.json()
        if "errors" in data:
            return str(data["errors"])
        elif "message" in data:
            return data["message"]
        else:
            return response.text[:200]
    except:
        return response.text[:200]

def change_locale(token, target_locale, thread, proxies, out_dir, original_line):
    proxy = get_proxy(proxies)
    with Session(impersonate="chrome", proxy=proxy) as s:
        r = s.patch("https://discord.com/api/v9/users/@me/settings",
                    data=cj({"locale": target_locale}), headers=headers(token))
        
        if r.status_code == 200:
            return save_success(original_line, target_locale, out_dir, thread)
        else:
            err = get_error_detail(r)
            C.log("FAIL", "Locale change failed", status=r.status_code, error=err[:100], thread=thread)
            return False

def save_success(original_line, target_locale, out_dir, thread):
    C.log("SUCCESS", "Locale changed", locale=target_locale, thread=thread)
    with LOCK:
        with open(os.path.join(out_dir, "changed.txt"), "a") as f:
            f.write(f"{original_line}\n")
    return True

def save_fail(line, out_dir):
    with LOCK:
        with open(os.path.join(out_dir, "failed.txt"), "a") as f:
            f.write(line + "\n")

def parse_line(line):
    line = line.strip()
    if not line:
        return None
    parts = line.split(":")
    if len(parts) >= 3:
        # email:pass:token...
        token = parts[2]
        return token
    else:
        # just token
        return parts[0]

def worker(line, target_locale, thread, proxies, out_dir):
    token = parse_line(line)
    if not token:
        save_fail(line, out_dir)
        return False
    try:
        result = change_locale(token, target_locale, thread, proxies, out_dir, line)
        if not result:
            save_fail(line, out_dir)
            return False
        return True
    except Exception as e:
        C.log("FAIL", "Exception", error=str(e)[:50], thread=thread)
        save_fail(line, out_dir)
        return False

def main():
    input_file = "tokens.txt"

    if not os.path.exists(input_file):
        C.log("ERROR", "file not found", file=input_file)
        sys.exit(1)

    with open(input_file) as f:
        lines = [l.strip() for l in f if l.strip()]

    proxies = load_proxies()

    # banner
    bannerprint()

    target_locale = input(f"\033[38;5;51m[?] Locale to change to: \033[0m").strip()
    threads = int(input(f"\033[38;5;51m[?] Threads: \033[0m"))
    print()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.join("output", ts)
    os.makedirs(out_dir, exist_ok=True)

    success = 0
    fail = 0

    with ThreadPoolExecutor(max_workers=threads) as pool:
        futures = {pool.submit(worker, line, target_locale, i+1, proxies, out_dir): line for i, line in enumerate(lines)}
        for future in as_completed(futures):
            if future.result():
                success += 1
            else:
                fail += 1

    print()
    C.log("DONE", "finished", success=str(success), failed=str(fail), output=out_dir)

if __name__ == "__main__":
    main()