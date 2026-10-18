#!/usr/bin/env python3
"""
hosts_toggler.py — HostsToggler (SudarshanTechLabs)   [UNVERIFIED — needs sudo to write /etc/hosts]

Toggles named blocks in /etc/hosts on/off for staging/testing. Each block is delimited by
markers so toggling only touches your own entries. Define blocks in blocks.json next to this
file. Writing /etc/hosts requires sudo:  sudo python3 hosts_toggler.py on staging

blocks.json example:
  { "staging": ["127.0.0.1 api.local", "127.0.0.1 cdn.local"],
    "block-social": ["0.0.0.0 twitter.com", "0.0.0.0 reddit.com"] }

Usage:
  python3 hosts_toggler.py list
  sudo python3 hosts_toggler.py on <name>
  sudo python3 hosts_toggler.py off <name>
  python3 hosts_toggler.py --about
"""
import sys
import json
import argparse
from pathlib import Path

HOSTS = Path("/etc/hosts")
BLOCKS = Path(__file__).resolve().parent / "blocks.json"
ABOUT = ("\n  HostsToggler v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def load_blocks():
    try:
        return json.loads(BLOCKS.read_text())
    except (OSError, json.JSONDecodeError):
        return {}


def marker(name):
    return f"# >>> hoststoggler:{name} >>>", f"# <<< hoststoggler:{name} <<<"


def read_hosts():
    return HOSTS.read_text()


def write_hosts(text):
    try:
        HOSTS.write_text(text)
    except PermissionError:
        print("permission denied — re-run with sudo:  sudo python3 hosts_toggler.py …")
        sys.exit(1)


def is_on(name, text):
    s, _ = marker(name)
    return s in text


def turn_on(name, entries):
    text = read_hosts()
    if is_on(name, text):
        print(f"  {name} already on"); return
    s, e = marker(name)
    block = "\n".join([s] + entries + [e])
    write_hosts(text.rstrip() + "\n" + block + "\n")
    print(f"  ✓ {name} on ({len(entries)} entries)")


def turn_off(name):
    text = read_hosts()
    s, e = marker(name)
    if s not in text:
        print(f"  {name} not active"); return
    before, _, rest = text.partition(s)
    if e not in rest:
        print(f"  end marker missing for {name} — /etc/hosts not changed, fix it by hand"); sys.exit(1)
    _, _, after = rest.partition(e)
    write_hosts((before.rstrip() + "\n" + after.lstrip()).rstrip() + "\n")
    print(f"  ✓ {name} off")


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="HostsToggler — toggle /etc/hosts blocks")
    ap.add_argument("action", choices=["list", "on", "off"])
    ap.add_argument("name", nargs="?")
    a = ap.parse_args()
    blocks = load_blocks()
    if a.action == "list":
        text = read_hosts()
        for name in blocks:
            print(f"  [{'x' if is_on(name, text) else ' '}] {name}  ({len(blocks[name])} entries)")
        if not blocks:
            print(f"  no blocks defined — create {BLOCKS}")
        return
    if not a.name or a.name not in blocks:
        print(f"unknown block: {a.name}. Defined: {', '.join(blocks) or '(none)'}"); sys.exit(2)
    if a.action == "on":
        turn_on(a.name, blocks[a.name])
    else:
        turn_off(a.name)


if __name__ == "__main__":
    main()
