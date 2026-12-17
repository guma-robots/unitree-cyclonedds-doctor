# Unitree CycloneDDS Doctor (`v1.0.0`)

[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-0D9488?style=flat-square)](#quickstart-30-seconds)
[![Tests](https://img.shields.io/badge/pytest-10_Passing-10B981?style=flat-square)](tests/test_doctor.py)
[![Platforms](https://img.shields.io/badge/Robots-G1_%7C_Go2_%7C_B2_%7C_R1_%7C_H2--X-0F172A?style=flat-square)](#built-in-robot-presets)
[![ROS 2](https://img.shields.io/badge/ROS_2-Humble_%7C_Jazzy-2563EB?style=flat-square)](#what-it-checks)

> **English** | [简体中文](README_zh.md)

**Fix Day-1 Unitree ROS 2 / CycloneDDS discovery failures in 10 seconds — pure Python `3.10+`, zero dependencies.**

> **⚡ 1-Line 30-Second Quickstart**: `pip install git+https://github.com/guma-robots/unitree-cyclonedds-doctor.git && unitree-cyclonedds-doctor diagnose --robot g1`  
> **⭐ Star this repo** if it caught a `ROS_LOCALHOST_ONLY` or Wi-Fi NIC trap · **💬 [ROS 2 / DDS Q&A](https://github.com/guma-robots/unitree-cyclonedds-doctor/discussions)** · **📦 [Hardware Quote (`EXW/FOB/DDP`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)** · **🔍 [48-Pt Used Inspection](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)**

---

## Real Terminal Output

![Unitree CycloneDDS Doctor Terminal Preview](docs/terminal_preview.svg)

---

## Diagnostic Flow

```mermaid
flowchart LR
    A[ROS 2 Env Vars] --> E[unitree-cyclonedds-doctor]
    B[Host NICs & MTU] --> E
    C[cyclonedds.xml] --> E
    D[127.0.0.1 & TTL=0 UDP] --> E
    E --> F{Verdict}
    F -->|PASS| G[Sim2Real / EDU Run]
    F -->|WARN / FAIL| H[Exact Fix + Clean XML + HTML5 Report]
```

---

## What It Checks

| Check | Day-1 Failure It Catches | Output & Fix |
| --- | --- | --- |
| **ROS 2 Env Traps** | `RMW_IMPLEMENTATION != rmw_cyclonedds_cpp`, `ROS_LOCALHOST_ONLY=1`, Jazzy `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` | Exact `export` command to fix |
| **NIC & Subnet Audit** | CycloneDDS binding `wlan0`, `docker0`, or `tun0` instead of wired Ethernet | Flags suspect NICs + MTU `< 1500` fragmentation risk (`--subnet` CIDR check) |
| **XML Validator** | Missing `<NetworkInterface>`, `AllowMulticast=false` without `<Peers>`, `MaxMessageSize > 1472B` | Strict exit code `2` + Windows `file:///C:/...` URI check |
| **Linux UDP Buffers** | Low `net.core.rmem_max` dropping bursty LiDAR / `rt/lowstate` packets | Exact `sysctl -w` fix |
| **Local UDP Probe** | Broken loopback or `TTL=0` local multicast (`239.255.0.1`) socket path | Round-trip latency (`ms`) + UFW port range `7400:7417/udp` |

---

## Quickstart (30 Seconds)

```bash
git clone https://github.com/guma-robots/unitree-cyclonedds-doctor.git
cd unitree-cyclonedds-doctor
pip install -e .

# 1. Run full diagnosis (catch env, NIC, kernel & XML issues)
unitree-cyclonedds-doctor diagnose --robot g1 --xml examples/sample_cyclonedds_bad.xml

# 2. Generate a clean CycloneDDS 0.10.x config pinned to wired eth0
unitree-cyclonedds-doctor generate-xml --iface eth0 --robot g1 --out cyclonedds.xml

# 3. Unicast fallback for lab switches that block multicast
unitree-cyclonedds-doctor generate-xml --iface eth0 --robot b2 --peer-ip 198.51.100.10 --out cyclonedds.xml

# 4. Export JSON + standalone HTML5 report (check a wired subnet CIDR optionally)
unitree-cyclonedds-doctor diagnose --robot g1 --xml cyclonedds.xml --subnet 198.51.100.0/24 --json diag.json --html diag.html

# 5. Print RTPS UDP discovery & user ports for ROS_DOMAIN_ID=0
unitree-cyclonedds-doctor ports --domain-id 0
```

---

## Built-in Robot Presets

| Preset | Robot | Link Type | Notes |
| --- | --- | --- | --- |
| `g1` | Unitree G1 / G1 EDU (29-DoF) | Wired Gigabit NIC | Pin wired NIC in `cyclonedds.xml`; EDU required for `rt/lowcmd` |
| `go2` | Unitree Go2 / Go2-W (EDU) | Wired Gigabit NIC | Direct wired Ethernet on robot LAN; AIR/PRO restrict SDK2 |
| `b2` | Unitree B2 / B2-W / B2-Ex | Wired Gigabit NIC | Pin wired NIC to avoid Wi-Fi / Docker bridge leaks |
| `r1` | Unitree R1 / R1-7a | Wired Gigabit NIC | `FragmentSize=1400B` for dual-arm telemetry |
| `h2-x` | Unitree H2 / H2-X (31-DoF) | Wired Gigabit NIC | Bipedal research & static display scope; use gantry |

---

## Testing & CI

```bash
pip install -e ".[dev]"
pytest -v
```

Workflow spec for GitHub Actions (`Python 3.10 / 3.11 / 3.12`) is in [`docs/ci.yml`](docs/ci.yml). Local suite passes **10/10 tests (`0.50s`)**.

---

## Safety Boundary

`unitree-cyclonedds-doctor` only runs loopback (`127.0.0.1`) and host-local `TTL=0` UDP probes. It never sends control packets to physical motors. Test policies in `unitree_mujoco` or Isaac Lab first, and keep a wired E-stop and overhead gantry in place on live hardware.

---

## Companion Tools & Hardware

- **Full Sim2Real Preflight**: [`guma-robots/unitree-sim2real-preflight-bench`](https://github.com/guma-robots/unitree-sim2real-preflight-bench) (Isaac Lab / MuJoCo gain & observation audits + Docker Humble/Jazzy generator)
- **48-Pt Used Inspection & DAQ QA**: [`unitree-used-inspection-cli`](https://github.com/guma-robots/unitree-used-inspection-cli) · [`humanoid-daq-audit`](https://github.com/guma-robots/humanoid-daq-audit) · [DAQ Center Workbench](https://www.lllrobots.com/daq-demo/)
- **2026 Answer Hub & Hugging Face Data**: [`lllrobots.com/en/guides/`](https://www.lllrobots.com/en/guides/?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [`zbr/unitree-sim2real-preflight-bench`](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) · [`zbr/used-vs-new-embodied-robot-tco-2026`](https://huggingface.co/datasets/zbr/used-vs-new-embodied-robot-tco-2026)
- **Hardware Sourcing & Pre-Owned Checks**: [GUMA Robots Quote (`EXW/FOB/DDP`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [GoomRobot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [JiFuBao (`48-Pt Inspection`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)

Released under the [MIT License](LICENSE). Maintained by [GUMA Robots Engineering](https://github.com/guma-robots).

<!-- GUMA-DOCS-CROSSLINK:BEGIN -->
## Field Troubleshooting & Open-Source Companion Docs

- **G1 EDU SDK2 DDS Timeout & Silent `rt/lowstate` Fixes**: https://guma-robots.github.io/docs/g1-edu-sdk2-dds-timeout/
- **Go2 Wi-Fi/AP vs Wired Ethernet SDK2 Routing Conflicts**: https://guma-robots.github.io/docs/go2-wifi-ap-vs-ethernet-sdk2/
- **ROS 2 & CycloneDDS 6-Trap Error Reference**: https://guma-robots.github.io/docs/cyclonedds-errors/
- **48-Point Pre-Owned Unitree Inspection (`NJ-01..NJ-48`)**: https://guma-robots.github.io/docs/48-point-used-inspection/
- **Interactive Developer Hub**: https://guma-robots.github.io/
- **Hugging Face Sim2Real Preflight Bench**: https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench
- **Hardware Quote / Lab Support**: https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_crosslink&utm_campaign=unitree-cyclonedds-doctor
<!-- GUMA-DOCS-CROSSLINK:END -->
