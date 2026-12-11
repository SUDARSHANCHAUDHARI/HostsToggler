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
import os
import re
import sys
import json
import shutil
import argparse
import tempfile
import ipaddress
from pathlib import Path

HOSTS = Path("/etc/hosts")
NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
HOST_RE = re.compile(r"(?=.{1,253}$)[A-Za-z0-9_-]{1,63}(\.[A-Za-z0-9_-]{1,63})*\.?")
BLOCKS = Path(__file__).resolve().parent / "blocks.json"
ABOUT = ("\n  HostsToggler v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def load_blocks():
    try:
        blocks = json.loads(BLOCKS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as err:
        print(f"cannot read {BLOCKS}: {err}"); sys.exit(2)
    if not isinstance(blocks, dict):
        print(f"{BLOCKS} must be a JSON object of name -> list of entries"); sys.exit(2)
    return blocks


def entry_error(entry):
    # One hosts line: "<IP> <hostname>... [# comment]". No control chars, no marker text.
    if not isinstance(entry, str):
        return "not a string"
    if any(ord(c) < 32 and c != "\t" or ord(c) == 127 for c in entry):
        return "contains a newline or control character"
    if "hoststoggler:" in entry:
        return "contains marker text"
    parts = entry.split("#", 1)[0].split()
    if len(parts) < 2:
        return "needs an IP and at least one hostname"
    try:
        ipaddress.ip_address(parts[0])
    except ValueError:
        return f"bad IP {parts[0]!r}"
    bad = [h for h in parts[1:] if not HOST_RE.fullmatch(h)]
    return f"bad hostname {bad[0]!r}" if bad else None


def block_errors(name, entries):
    if not NAME_RE.fullmatch(name):
        return [f"block name {name!r} may only use letters, digits, '.', '_' and '-'"]
    if not isinstance(entries, list):
        return [f"{name}: entries must be a list"]
    return [f"{name}[{i}] {err}: {e!r}" for i, e in enumerate(entries) if (err := entry_error(e))]


def marker(name):
    return f"# >>> hoststoggler:{name} >>>", f"# <<< hoststoggler:{name} <<<"


def read_hosts():
    return HOSTS.read_text(encoding="utf-8")


def write_hosts(text):
    # Back up, write a temp file beside HOSTS, then swap it in atomically so a crash never truncates it.
    tmp = None
    try:
        shutil.copy2(HOSTS, HOSTS.with_name(HOSTS.name + ".hoststoggler.bak"))
        fd, tmp = tempfile.mkstemp(dir=HOSTS.parent, prefix=".hosts.hoststoggler.")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, HOSTS.stat().st_mode & 0o7777)  # mkstemp creates 0600; hosts must stay world-readable
        os.replace(tmp, HOSTS)
    except PermissionError:
        print("permission denied — re-run with sudo:  sudo python3 hosts_toggler.py …")
        sys.exit(1)
    finally:
        if tmp and os.path.exists(tmp):  # only left behind if the swap did not happen
            os.unlink(tmp)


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
    errors = block_errors(a.name, blocks[a.name] if a.action == "on" else [])
    if errors:
        print("blocks.json has invalid entries — /etc/hosts not changed:")
        for err in errors:
            print(f"  {err}")
        sys.exit(2)
    if a.action == "on":
        turn_on(a.name, blocks[a.name])
    else:
        turn_off(a.name)


if __name__ == "__main__":
    main()
