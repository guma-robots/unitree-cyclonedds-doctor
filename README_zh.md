# Unitree CycloneDDS Doctor（`v1.0.0`）

[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-0D9488?style=flat-square)](#30-秒快速上手)
[![Tests](https://img.shields.io/badge/pytest-10_通过-10B981?style=flat-square)](tests/test_doctor.py)
[![Platforms](https://img.shields.io/badge/支持机型-G1_%7C_Go2_%7C_B2_%7C_R1_%7C_H2--X-0F172A?style=flat-square)](#内置机型网络预设)
[![ROS 2](https://img.shields.io/badge/ROS_2-Humble_%7C_Jazzy-2563EB?style=flat-square)](#核心检查项)

> [English](README.md) | **简体中文**

**10 秒揪出宇树 ROS 2 / CycloneDDS 第一天连不上机器人的网络坑——纯 Python `3.10+`，零第三方依赖。**

> **⚡ 1 行命令 30 秒跑通**：`pip install git+https://github.com/guma-robots/unitree-cyclonedds-doctor.git && unitree-cyclonedds-doctor diagnose --robot g1`  
> **⭐ 如果帮您省下半天排障时间，欢迎点击右上角 Star 收藏！** · **💬 [ROS 2 / DDS 问答](https://github.com/guma-robots/unitree-cyclonedds-doctor/discussions)** · **📦 [EDU 整机报价与出口咨询](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)** · **🔍 [48 项二手验机指南](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)**

---

## 实测终端输出预览

![Unitree CycloneDDS Doctor Terminal Preview](docs/terminal_preview.svg)

---

## 诊断流程

```mermaid
flowchart LR
    A[ROS 2 环境变量] --> E[unitree-cyclonedds-doctor]
    B[本机网卡与 MTU] --> E
    C[cyclonedds.xml 体检] --> E
    D[127.0.0.1 与 TTL=0 UDP] --> E
    E --> F{结论}
    F -->|PASS| G[仿真与 EDU 实机联调]
    F -->|WARN / FAIL| H[精确修复命令 + 防踩坑 XML + HTML5 报告]
```

---

## 核心检查项

| 检查项 | 直接揪出的第一天高频故障 | 给出结果 |
| --- | --- | --- |
| **ROS 2 环境变量坑** | `RMW_IMPLEMENTATION` 不是 `rmw_cyclonedds_cpp`、`ROS_LOCALHOST_ONLY=1`、Jazzy `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` | 直接给出 `export` 修复命令 |
| **网卡与网段检查** | CycloneDDS 误绑 `wlan0`、`docker0` 或 VPN，未绑定有线网卡 | 标出可疑网卡与 MTU `< 1500` 分片风险（支持 `--subnet` CIDR 核验） |
| **XML 配置体检** | 漏写 `<NetworkInterface>`、`AllowMulticast=false` 却没配 `<Peers>`、`MaxMessageSize > 1472B` | `--strict` 返回退出码 `2`，兼容 Windows `file:///C:/...` 路径 |
| **Linux 内核缓冲** | `net.core.rmem_max` 过小导致雷达/`rt/lowstate` 丢包 | 直接给出 `sysctl -w` 命令 |
| **本机 UDP 探测** | 回环与本机组播 `239.255.0.1 (TTL=0)` 不通 | 实测往返延迟（ms）并给出防火墙放行端口 `7400:7417/udp` |

---

## 30 秒快速上手

```bash
git clone https://github.com/guma-robots/unitree-cyclonedds-doctor.git
cd unitree-cyclonedds-doctor
pip install -e .

# 1. 运行全套诊断（故意用错误示例验证排查能力）
unitree-cyclonedds-doctor diagnose --robot g1 --xml examples/sample_cyclonedds_bad.xml

# 2. 一键生成绑定有线网卡 eth0 的防踩坑 CycloneDDS 0.10.x 配置
unitree-cyclonedds-doctor generate-xml --iface eth0 --robot g1 --out cyclonedds.xml

# 3. 交换机禁组播时生成单播 Peer 配置
unitree-cyclonedds-doctor generate-xml --iface eth0 --robot b2 --peer-ip 198.51.100.10 --out cyclonedds.xml

# 4. 导出 JSON 与零 CDN 单文件 HTML5 诊断报告（可追加 --subnet 校验网段）
unitree-cyclonedds-doctor diagnose --robot g1 --xml cyclonedds.xml --subnet 198.51.100.0/24 --json diag.json --html diag.html

# 5. 计算 ROS_DOMAIN_ID=0 对应的 RTPS UDP 发现端口与数据端口
unitree-cyclonedds-doctor ports --domain-id 0
```

---

## 内置机型网络预设

| 预设名 | 适用平台 | 接入方式 | 工程提示 |
| --- | --- | --- | --- |
| `g1` | 宇树 G1 / G1 EDU（29-DoF） | 有线千兆网卡 | 在 `cyclonedds.xml` 固定有线网卡；`rt/lowcmd` 需 EDU 版 |
| `go2` | 宇树 Go2 / Go2-W（EDU） | 有线千兆网卡 | 接入机器人有线局域网；AIR/PRO 限制官方 SDK2 底层控制 |
| `b2` | 宇树 B2 / B2-W / B2-Ex | 有线千兆网卡 | 必须显式绑定有线网卡，避免切到 Wi-Fi 或 Docker 网桥 |
| `r1` | 宇树 R1 / R1-7a | 有线千兆网卡 | `FragmentSize=1400B` 适配双臂高频状态流 |
| `h2-x` | 宇树 H2 / H2-X（31-DoF） | 有线千兆网卡 | 仅限双足科研与静态展示场景；实机务必配龙门架 |

---

## 测试与 CI

```bash
pip install -e ".[dev]"
pytest -v
```

GitHub Actions 流水线模板（`Python 3.10 / 3.11 / 3.12`）见 [`docs/ci.yml`](docs/ci.yml)；本地全套单元测试 **10/10 通过（`0.50s`）**。

---

## 安全边界

本工具仅向 `127.0.0.1` 与本机组播（`TTL=0`）发探测包，不会向任何真机电机下发控制帧。策略上真机前务必先过 `unitree_mujoco` 或 Isaac Lab 仿真，并配齐龙门吊架和有线急停开关。

---

## 配套工具与硬件资源

- **全量 Sim2Real 预检**：[`guma-robots/unitree-sim2real-preflight-bench`](https://github.com/guma-robots/unitree-sim2real-preflight-bench)（Isaac Lab / MuJoCo 增益与观测校验 + Docker Humble/Jazzy 模板）
- **48 项二手验机与数采质检**：[`unitree-used-inspection-cli`](https://github.com/guma-robots/unitree-used-inspection-cli) · [`humanoid-daq-audit`](https://github.com/guma-robots/humanoid-daq-audit) · [DAQ Center 在线工作台](https://www.lllrobots.com/daq-demo/)
- **2026 选型指南与 Hugging Face 数据集**：[`lllrobots.com/guides/`](https://www.lllrobots.com/guides/?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [`zbr/unitree-sim2real-preflight-bench`](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) · [`zbr/used-vs-new-embodied-robot-tco-2026`](https://huggingface.co/datasets/zbr/used-vs-new-embodied-robot-tco-2026)
- **整机采购与二手验机**：[鼓马机器人报价 (`EXW/FOB/DDP`)](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [GoomRobot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor) · [机复宝 JiFuBao (`48 项验机`)](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-cyclonedds-doctor)

基于 [MIT License](LICENSE) 开源，由 [GUMA Robots Engineering](https://github.com/guma-robots) 维护。
