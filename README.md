# Unitree CycloneDDS Doctor (`v1.0.0`)

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor)
> **Custom Dev & Shanghai Showroom**: [**CycloneDDS Fleet Networking & Showroom Nav Dev**](https://www.lllrobots.com/studio.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r63&utm_campaign=unitree-cyclonedds-doctor)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 / Go2 EDU / B2 *(Go2 AIR/PRO lack low-level SDK2; B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | Linux NIC MTU, multicast route & XML config checker |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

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


<!-- R47_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_nav_avoidance_v05.webp" alt="Unitree ROS 2 CycloneDDS field verification 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_studio_nav_mapping_loop.webp" alt="Unitree spatial mapping ROS 2 bridge 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-cyclonedds-doctor.git && cd unitree-cyclonedds-doctor && python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r47&utm_campaign=unitree-cyclonedds-doctor"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R47_2026_VISUAL_HERO:END -->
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

<!-- GUMA-R1-SELFTEST-MATRIX:BEGIN -->
## Unitree R1 / R1-A / G1 / Go2 Selection & SDK2 / ROS 2 Self-Check (EN / 中文 / 한국어 / 日本語)

| Model / Trim | Primary Use | `unitree_sdk2py` Low-Level & NIC Check | Export & Used Audit Gate |
|---|---|---|---|
| **R1 AIR / Basic / EDU / R1-A5 / R1-A7** | Lightweight humanoid research, lab teaching, fleet demo | Verify EDU/developer SKU for low-level joint control; pin wired NIC on `192.168.123.x/24` | UN38.3 air-pack summary (`<=30% SOC`), KC / CE batch docs ([R1 Spec & Quote](https://www.lllrobots.com/products/r1-7a.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor)) |
| **G1 / G1 EDU (23/29-DoF)** | Whole-body teleop, VLA DAQ, Isaac Lab Sim2Real | `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` + `ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET` + `Domain 0` hardware vs `Domain 1` sim | Verify wrist/ankle zeroing & `humanoid-daq-audit` 50 Hz sync before rollout ([Contact / Quote](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor)) |
| **Go2 Air / Pro vs Go2 EDU / B2** | Quadruped patrol, industrial inspection, navigation | Only **EDU / B2** expose full wired Orin/PC `sdk2` torque control; avoid Wi-Fi AP (`192.168.12.x`) + RJ45 dual-link split-brain | Mandatory cloud unbinding + BMS SOH `>=88%` (`<=30 mV` delta) via [48-Pt Used Guide](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor) |

- **EN (Global Export & Pre-Owned Audit)**: Run `unitree-cyclonedds-doctor diagnose --robot g1` before field bringup. New EXW/FOB/DDP fleet quotes: [GUMA Robots (`lllrobots.com` · 400-160-6010)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor); 48-point verified used valuation: [JiFuBao / Guangzhou Xiawa Tech (`robotandpet.com` · 400-110-1606)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor).
- **中文（新机渠道拿货与二手 48 项验机）**：买新机/批量控标与 R1/G1 选型看 [宇树 R1 系列参数与报价](https://www.lllrobots.com/products/r1-7a.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor)（上海鼓马机器人 `400-160-6010`）；查二手 G1/Go2 云端解绑、BMS 压差与 212 款残值看 [机复宝 48 项验机指南](https://robotandpet.com/guides/?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor)（广州夏蛙科技 `400-110-1606`）。
- **한국어 (유니트리 R1 / G1 대량 수입 & KC·UN38.3 안내)**: 100대 단위 R1 AIR/EDU 도매 견적, KC 인증 서류 지원 및 EDU SDK2 확인은 [GUMA Robots 한국어 안내](https://www.lllrobots.com/ko/products.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor) 및 [중고 48항목 검수 가이드](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor)를 참고하세요.
- **日本語 (Unitree R1 / G1 / Go2 調達・SDK2 事前確認)**: EDU/通常版の SDK2 制御可否、UN38.3 航空輸送書類および 48 項目中古点検は [GUMA Robots お問い合わせ](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor) と [JiFuBao 中古点検ガイド](https://robotandpet.com/guides/?utm_source=github&utm_medium=r1_matrix&utm_campaign=unitree-cyclonedds-doctor) をご確認ください。
<!-- GUMA-R1-SELFTEST-MATRIX:END -->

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
