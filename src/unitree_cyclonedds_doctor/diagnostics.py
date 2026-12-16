"""Offline & host-local CycloneDDS / ROS 2 diagnostics engine."""

from __future__ import annotations

import ipaddress
import json
import os
import platform
import re
import socket
import struct
import subprocess
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Mapping

from .profiles import compute_rtps_ports, get_robot_profile


def _resolve_cyclonedds_uri(uri: str) -> Path | None:
    """Resolve CYCLONEDDS_URI (POSIX file:///... or Windows file://C:/... or raw path)."""
    raw = uri.strip()
    if not raw or raw.startswith("<"):
        return None
    if raw.lower().startswith("file://"):
        parsed = urllib.parse.urlparse(raw)
        if parsed.netloc and len(parsed.netloc) == 2 and parsed.netloc[1] == ":":
            return Path(parsed.netloc + parsed.path)
        path_part = urllib.parse.unquote(parsed.path)
        if os.name == "nt" and len(path_part) >= 3 and path_part[0] == "/" and path_part[2] == ":":
            path_part = path_part[1:]
        return Path(path_part)
    return Path(raw)


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def audit_cyclonedds_xml(source: str | Path) -> dict[str, Any]:
    """Audit a CycloneDDS XML file or raw XML string for Unitree Day-1 pitfalls."""
    findings: list[dict[str, str]] = []
    xml_text = ""
    origin = str(source)

    if isinstance(source, Path) or (isinstance(source, str) and not source.lstrip().startswith("<")):
        path = Path(source)
        origin = str(path)
        if not path.exists():
            return {
                "origin": origin,
                "valid_xml": False,
                "passed": False,
                "interfaces": [],
                "domain_id": None,
                "findings": [
                    {
                        "severity": "error",
                        "code": "XML_MISSING",
                        "message": f"CycloneDDS XML file not found: {path}",
                        "fix": "Generate a clean config with: unitree-cyclonedds-doctor generate-xml --iface eth0 --robot g1 --out cyclonedds.xml",
                    }
                ],
            }
        xml_text = path.read_text(encoding="utf-8", errors="replace")
    else:
        origin = "<inline-xml>"
        xml_text = source

    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        return {
            "origin": origin,
            "valid_xml": False,
            "passed": False,
            "interfaces": [],
            "domain_id": None,
            "findings": [
                {
                    "severity": "error",
                    "code": "XML_PARSE_ERROR",
                    "message": f"Malformed XML: {exc}",
                    "fix": "Validate XML syntax or regenerate via generate-xml.",
                }
            ],
        }

    domain_id: str | None = None
    interfaces: list[str] = []
    allow_multicast: str | None = None
    max_msg_bytes: int | None = None
    frag_bytes: int | None = None
    peers: list[str] = []
    rmem_min_text: str | None = None

    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        if tag == "Domain" and domain_id is None:
            domain_id = elem.attrib.get("id", "any")
        elif tag == "NetworkInterface":
            iface_name = elem.attrib.get("name") or elem.attrib.get("address") or (elem.text or "").strip()
            if iface_name:
                interfaces.append(iface_name)
        elif tag == "NetworkInterfaceAddress" and (elem.text or "").strip():
            interfaces.append(elem.text.strip())
        elif tag == "AllowMulticast" and (elem.text or "").strip():
            allow_multicast = elem.text.strip().lower()
        elif tag == "MaxMessageSize" and (elem.text or "").strip():
            max_msg_bytes = _parse_size_bytes(elem.text.strip())
        elif tag == "FragmentSize" and (elem.text or "").strip():
            frag_bytes = _parse_size_bytes(elem.text.strip())
        elif tag == "SocketReceiveBufferSize":
            rmem_min_text = elem.attrib.get("min") or (elem.text or "").strip()
        elif tag == "Peer":
            addr = elem.attrib.get("Address") or elem.attrib.get("address") or (elem.text or "").strip()
            if addr:
                peers.append(addr)

    if not interfaces:
        findings.append(
            {
                "severity": "error",
                "code": "NO_PINNED_NIC",
                "message": "No NetworkInterface pinned; CycloneDDS may bind Wi-Fi, docker0, or Tailscale.",
                "fix": "Pin your wired robot NIC under <Interfaces><NetworkInterface name=\"eth0\"/></Interfaces>.",
            }
        )
    for nic in interfaces:
        low = nic.lower()
        if low.startswith(("wl", "wlan", "docker", "veth", "br-", "tun", "tap", "tailscale", "utun")):
            findings.append(
                {
                    "severity": "warn",
                    "code": "SUSPECT_NIC",
                    "message": f"Pinned interface '{nic}' looks like Wi-Fi/container/VPN rather than wired Ethernet.",
                    "fix": "Switch to your wired Gigabit interface (e.g., eth0 or enp*).",
                }
            )
    if allow_multicast == "false" and not peers:
        findings.append(
            {
                "severity": "error",
                "code": "MULTICAST_OFF_NO_PEERS",
                "message": "AllowMulticast is false without any <Peers><Peer Address=\"...\"/></Peers>; discovery will never complete.",
                "fix": "Either enable AllowMulticast=true or add --peer-ip <ROBOT_LAN_IP>.",
            }
        )
    if max_msg_bytes is not None and max_msg_bytes > 1472:
        findings.append(
            {
                "severity": "warn",
                "code": "OVERSIZE_MESSAGE",
                "message": f"MaxMessageSize={max_msg_bytes}B exceeds standard 1500 MTU UDP payload (1472B) and risks IP fragmentation.",
                "fix": "Set <MaxMessageSize>1472B</MaxMessageSize> and <FragmentSize>1400B</FragmentSize>.",
            }
        )
    if frag_bytes is not None and frag_bytes > 1400:
        findings.append(
            {
                "severity": "warn",
                "code": "OVERSIZE_FRAGMENT",
                "message": f"FragmentSize={frag_bytes}B may exceed 1500B Ethernet frames once RTPS/UDP headers are added.",
                "fix": "Set <FragmentSize>1400B</FragmentSize>.",
            }
        )
    if not rmem_min_text:
        findings.append(
            {
                "severity": "info",
                "code": "NO_RCVBUF_HINT",
                "message": "SocketReceiveBufferSize min is unset; bursty LiDAR/depth/LowState streams can drop packets.",
                "fix": "Add <Internal><SocketReceiveBufferSize min=\"10MB\"/></Internal>.",
            }
        )

    has_error = any(f["severity"] == "error" for f in findings)
    return {
        "origin": origin,
        "valid_xml": True,
        "passed": not has_error,
        "domain_id": domain_id,
        "interfaces": interfaces,
        "allow_multicast": allow_multicast,
        "peers": peers,
        "findings": findings,
    }


def _parse_size_bytes(val: str) -> int | None:
    m = re.match(r"^\s*(\d+)\s*([kmg]?i?b)?\s*$", val, re.I)
    if not m:
        return None
    num = int(m.group(1))
    unit = (m.group(2) or "b").lower()
    mult = {"b": 1, "kb": 1000, "kib": 1024, "mb": 1000**2, "mib": 1024**2, "gb": 1000**3, "gib": 1024**3}
    return num * mult.get(unit, 1)


def inspect_ros_env(env: Mapping[str, str] | None = None, expected_domain: int = 0) -> list[dict[str, str]]:
    """Detect common Day-1 ROS 2 Humble / Jazzy & CycloneDDS environment pitfalls."""
    source = os.environ if env is None else env
    checks: list[dict[str, str]] = []

    rmw = (source.get("RMW_IMPLEMENTATION") or "").strip()
    if rmw and rmw != "rmw_cyclonedds_cpp":
        checks.append(
            {
                "name": "RMW_IMPLEMENTATION",
                "status": "error",
                "detail": f"Set to '{rmw}' instead of 'rmw_cyclonedds_cpp'.",
                "fix": "export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp",
            }
        )
    elif not rmw:
        checks.append(
            {
                "name": "RMW_IMPLEMENTATION",
                "status": "warn",
                "detail": "Unset (ROS 2 defaults to FastDDS unless overridden).",
                "fix": "export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp",
            }
        )
    else:
        checks.append({"name": "RMW_IMPLEMENTATION", "status": "ok", "detail": rmw, "fix": ""})

    if (source.get("ROS_LOCALHOST_ONLY") or "").strip() == "1":
        checks.append(
            {
                "name": "ROS_LOCALHOST_ONLY",
                "status": "error",
                "detail": "ROS_LOCALHOST_ONLY=1 blocks all traffic to physical Unitree robots.",
                "fix": "unset ROS_LOCALHOST_ONLY (or export ROS_LOCALHOST_ONLY=0)",
            }
        )

    disc_range = (source.get("ROS_AUTOMATIC_DISCOVERY_RANGE") or "").strip().upper()
    if disc_range == "LOCALHOST":
        checks.append(
            {
                "name": "ROS_AUTOMATIC_DISCOVERY_RANGE",
                "status": "error",
                "detail": "ROS 2 Jazzy ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST isolates nodes from the robot.",
                "fix": "export ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET",
            }
        )

    dom_raw = (source.get("ROS_DOMAIN_ID") or "").strip()
    if dom_raw:
        try:
            dom = int(dom_raw)
            if dom != expected_domain:
                checks.append(
                    {
                        "name": "ROS_DOMAIN_ID",
                        "status": "warn",
                        "detail": f"ROS_DOMAIN_ID={dom} differs from recommended robot domain {expected_domain}.",
                        "fix": f"Ensure your robot and host share ROS_DOMAIN_ID={dom}.",
                    }
                )
            else:
                checks.append({"name": "ROS_DOMAIN_ID", "status": "ok", "detail": str(dom), "fix": ""})
        except ValueError:
            checks.append(
                {
                    "name": "ROS_DOMAIN_ID",
                    "status": "error",
                    "detail": f"Non-integer ROS_DOMAIN_ID='{dom_raw}'.",
                    "fix": f"export ROS_DOMAIN_ID={expected_domain}",
                }
            )
    else:
        checks.append({"name": "ROS_DOMAIN_ID", "status": "ok", "detail": f"default ({expected_domain})", "fix": ""})

    uri = (source.get("CYCLONEDDS_URI") or "").strip()
    if not uri:
        checks.append(
            {
                "name": "CYCLONEDDS_URI",
                "status": "warn",
                "detail": "Unset; CycloneDDS will probe all host NICs including Wi-Fi/Docker.",
                "fix": "export CYCLONEDDS_URI=file://$PWD/cyclonedds.xml",
            }
        )
    else:
        resolved = _resolve_cyclonedds_uri(uri)
        if resolved is not None:
            xml_rep = audit_cyclonedds_xml(resolved)
            st = "ok" if xml_rep["passed"] else "error"
            detail = f"{resolved} ({'PASS' if xml_rep['passed'] else xml_rep['findings'][0]['message']})"
            fix = "" if xml_rep["passed"] else xml_rep["findings"][0].get("fix", "")
            checks.append({"name": "CYCLONEDDS_URI", "status": st, "detail": detail, "fix": fix})
        else:
            checks.append({"name": "CYCLONEDDS_URI", "status": "ok", "detail": "inline XML configured", "fix": ""})

    return checks


def inspect_host_interfaces(robot_subnet: str | None = None) -> list[dict[str, Any]]:
    """Inspect local network interfaces safely without external packages."""
    ifaces: list[dict[str, Any]] = []
    target_net = None
    if robot_subnet and "/" in robot_subnet:
        target_net = ipaddress.ip_network(robot_subnet, strict=False)

    if platform.system().lower() == "linux":
        sys_net = Path("/sys/class/net")
        ip_addrs: dict[str, list[str]] = {}
        try:
            out = subprocess.check_output(["ip", "-j", "addr"], text=True, timeout=3)
            for item in json.loads(out):
                name = item.get("ifname", "")
                addrs = [
                    f"{ai.get('local')}/{ai.get('prefixlen')}"
                    for ai in item.get("addr_info", [])
                    if ai.get("family") == "inet" and ai.get("local")
                ]
                ip_addrs[name] = addrs
        except Exception:
            pass

        if sys_net.exists():
            for entry in sorted(sys_net.iterdir()):
                name = entry.name
                operstate = (entry / "operstate").read_text().strip() if (entry / "operstate").exists() else "unknown"
                mtu_txt = (entry / "mtu").read_text().strip() if (entry / "mtu").exists() else "0"
                mtu = int(mtu_txt) if mtu_txt.isdigit() else 0
                addrs = ip_addrs.get(name, [])
                on_robot_subnet = bool(target_net and any(ipaddress.ip_interface(a).ip in target_net for a in addrs))
                ifaces.append(
                    {
                        "name": name,
                        "operstate": operstate,
                        "mtu": mtu,
                        "ipv4": addrs,
                        "on_robot_subnet": on_robot_subnet,
                        "is_loopback": name == "lo",
                    }
                )
            return ifaces

    # Cross-platform fallback via socket hostname lookup
    host_ips: list[str] = []
    try:
        for res in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = res[4][0]
            if ip not in host_ips:
                host_ips.append(ip)
    except OSError:
        pass
    for idx, ip in enumerate(host_ips):
        in_sub = bool(target_net and ipaddress.ip_address(ip) in target_net)
        ifaces.append(
            {
                "name": f"host_ipv4_{idx}",
                "operstate": "up",
                "mtu": 1500,
                "ipv4": [f"{ip}/24"],
                "on_robot_subnet": in_sub,
                "is_loopback": ip.startswith("127."),
            }
        )
    return ifaces


def inspect_kernel_udp_buffers() -> dict[str, Any]:
    """Read Linux net.core.rmem_max / wmem_max when available."""
    if platform.system().lower() != "linux":
        return {"platform": platform.system(), "checked": False, "rmem_max": None, "wmem_max": None, "ok": True}
    rmem_p = Path("/proc/sys/net/core/rmem_max")
    wmem_p = Path("/proc/sys/net/core/wmem_max")
    rmem = int(rmem_p.read_text().strip()) if rmem_p.exists() else None
    wmem = int(wmem_p.read_text().strip()) if wmem_p.exists() else None
    ok = (rmem is None or rmem >= 8_388_608) and (wmem is None or wmem >= 2_097_152)
    return {"platform": "Linux", "checked": True, "rmem_max": rmem, "wmem_max": wmem, "ok": ok}


def run_udp_probe(count: int = 5, timeout_s: float = 0.5) -> dict[str, Any]:
    """Run strictly host-local UDP loopback & TTL=0 multicast latency probe."""
    loopback_rtts_ms: list[float] = []
    recv_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        recv_sock.bind(("127.0.0.1", 0))
        recv_sock.settimeout(timeout_s)
        port = recv_sock.getsockname()[1]
        for i in range(max(1, count)):
            payload = f"guma-dds-probe-{i}".encode("ascii")
            t0 = time.perf_counter()
            send_sock.sendto(payload, ("127.0.0.1", port))
            data, _ = recv_sock.recvfrom(1024)
            dt_ms = (time.perf_counter() - t0) * 1000.0
            if data == payload:
                loopback_rtts_ms.append(round(dt_ms, 3))
    finally:
        recv_sock.close()
        send_sock.close()

    # Check whether local multicast (TTL=0) socket send works cleanly without touching LAN
    mcast_ok = False
    mcast_err = ""
    msock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    try:
        msock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack("b", 0))
        msock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)
        msock.sendto(b"guma-ttl0-probe", ("239.255.0.1", 7400))
        mcast_ok = True
    except OSError as exc:
        mcast_err = str(exc)
    finally:
        msock.close()

    avg_ms = round(sum(loopback_rtts_ms) / len(loopback_rtts_ms), 3) if loopback_rtts_ms else None
    return {
        "loopback_sent": max(1, count),
        "loopback_received": len(loopback_rtts_ms),
        "loopback_avg_ms": avg_ms,
        "multicast_ttl0_send_ok": mcast_ok,
        "multicast_error": mcast_err,
        "passed": len(loopback_rtts_ms) == max(1, count),
    }


def run_diagnosis(
    robot: str = "g1",
    xml_path: str | Path | None = None,
    domain_id: int | None = None,
    subnet: str | None = None,
    env: Mapping[str, str] | None = None,
    probe_count: int = 3,
) -> dict[str, Any]:
    """Run complete Day-1 CycloneDDS diagnostic sweep for a target Unitree robot."""
    prof = get_robot_profile(robot)
    dom = prof.recommended_domain_id if domain_id is None else domain_id
    env_checks = inspect_ros_env(env=env, expected_domain=dom)
    xml_report = audit_cyclonedds_xml(xml_path) if xml_path else None
    ifaces = inspect_host_interfaces(subnet)
    kernel = inspect_kernel_udp_buffers()
    udp = run_udp_probe(count=probe_count)
    ports = compute_rtps_ports(domain_id=dom, max_participants=4)

    issues: list[dict[str, str]] = []
    for c in env_checks:
        if c["status"] in ("error", "warn"):
            issues.append({"severity": c["status"], "source": c["name"], "message": c["detail"], "fix": c["fix"]})
    if xml_report:
        for f in xml_report["findings"]:
            issues.append({"severity": f["severity"], "source": "cyclonedds.xml", "message": f["message"], "fix": f["fix"]})
    if not kernel["ok"]:
        issues.append(
            {
                "severity": "warn",
                "source": "sysctl_rmem",
                "message": f"net.core.rmem_max={kernel['rmem_max']} (< 8MB) risks CycloneDDS packet drops.",
                "fix": "sudo sysctl -w net.core.rmem_max=10485760 net.core.wmem_max=2097152",
            }
        )
    if subnet and not any(i["on_robot_subnet"] for i in ifaces):
        issues.append(
            {
                "severity": "warn",
                "source": "subnet_match",
                "message": f"No host IPv4 address currently detected inside target subnet {subnet}.",
                "fix": "Assign a static IP in your wired robot Ethernet subnet (check OEM manual).",
            }
        )
    if not udp["passed"]:
        issues.append(
            {
                "severity": "error",
                "source": "udp_loopback",
                "message": "Host loopback UDP probe lost packets.",
                "fix": "Check local host firewall rules on UDP ports 7400-7450.",
            }
        )

    errors = sum(1 for i in issues if i["severity"] == "error")
    warns = sum(1 for i in issues if i["severity"] == "warn")
    verdict = "FAIL" if errors > 0 else ("WARN" if warns > 0 else "PASS")

    return {
        "schema": "guma_cyclonedds_doctor/1.0",
        "robot": prof.to_dict(),
        "domain_id": dom,
        "verdict": verdict,
        "error_count": errors,
        "warning_count": warns,
        "rtps_ports": ports,
        "env_checks": env_checks,
        "xml_audit": xml_report,
        "interfaces": ifaces,
        "kernel_udp": kernel,
        "udp_probe": udp,
        "issues": issues,
    }
