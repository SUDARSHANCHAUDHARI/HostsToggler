<h1 align="center">HostsToggler</h1>

<p align="center">Toggles named blocks in /etc/hosts on/off for staging/testing</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

> ⚠️ **v1.0 — written but not yet verified on-device.** Test on your machine before relying on it.

Toggles named blocks in `/etc/hosts` on and off for staging/testing. Each block is fenced with markers so toggling only touches your own entries; blocks are defined in `blocks.json`. Writing `/etc/hosts` needs `sudo`.

## Screenshot

<!-- Add a screenshot at docs/screenshot.png, then uncomment:
<p align="center"><img src="docs/screenshot.png" alt="HostsToggler screenshot" width="640"></p>
-->
_Screenshot coming soon._

## Installation

Clone the private repository, then run the documented commands from its root. Install any dependencies listed under Requirements.

```bash
git clone https://github.com/SUDARSHANCHAUDHARI/HostsToggler.git
cd HostsToggler
```

## Usage

```bash
python3 hosts_toggler.py list
sudo python3 hosts_toggler.py on <name>
sudo python3 hosts_toggler.py off <name>
python3 hosts_toggler.py --about
```

## Requirements

- run with `sudo` (edits system state)

## Tools catalog

Part of the private [SudarshanTechLabs Tools Catalog](https://github.com/SUDARSHANCHAUDHARI/ToolsCatalog), which tracks related utilities and portfolio readiness.

## About

**HostsToggler** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
