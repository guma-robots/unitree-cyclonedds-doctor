"""Command-line entry point for unitree-cyclonedds-doctor."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .diagnostics import audit_cyclonedds_xml, run_diagnosis, run_udp_probe
from .profiles import ROBOT_PROFILES, compute_rtps_ports
from .report import format_terminal_report, render_html_report
from .xml_gen import generate_cyclonedds_xml


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-cyclonedds-doctor",
        description="10-second offline/host-local CycloneDDS & ROS 2 network doctor for Unitree robots.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_diag = sub.add_parser("diagnose", help="Run full ROS 2 / CycloneDDS / NIC / UDP diagnostic sweep")
    p_diag.add_argument("--robot", default="g1", help="Robot profile (g1, go2, b2, r1, h2-x)")
    p_diag.add_argument("--xml", default=None, help="Optional cyclonedds.xml path to audit")
    p_diag.add_argument("--domain-id", type=int, default=None, help="Override ROS_DOMAIN_ID")
    p_diag.add_argument("--subnet", default=None, help="Optional target robot CIDR (e.g. 198.51.100.0/24)")
    p_diag.add_argument("--probe-count", type=int, default=3, help="Host-local UDP probe packets")
    p_diag.add_argument("--json", dest="json_out", default=None, help="Write JSON report to path")
    p_diag.add_argument("--html", dest="html_out", default=None, help="Write zero-CDN HTML5 report to path")
    p_diag.add_argument("--strict", action="store_true", help="Exit with code 2 on errors (or 1 on warnings)")

    p_udp = sub.add_parser("udp-probe", help="Run host-local UDP loopback and TTL=0 multicast probe")
    p_udp.add_argument("--count", type=int, default=5, help="Packet count (default 5)")

    p_xml = sub.add_parser("generate-xml", help="Generate pitfall-proof CycloneDDS 0.10.x XML")
    p_xml.add_argument("--iface", default="eth0", help="Wired Ethernet interface name")
    p_xml.add_argument("--robot", default="g1", help="Target Unitree robot profile")
    p_xml.add_argument("--domain-id", type=int, default=None, help="DDS domain ID (default 0)")
    p_xml.add_argument("--peer-ip", action="append", default=[], help="Optional unicast peer IP (disables multicast)")
    p_xml.add_argument("--out", default=None, help="Output file path (prints to stdout if omitted)")

    p_aud = sub.add_parser("audit-xml", help="Audit an existing cyclonedds.xml file")
    p_aud.add_argument("path", help="Path to cyclonedds.xml")
    p_aud.add_argument("--strict", action="store_true", help="Exit non-zero if any error finding exists")

    p_ports = sub.add_parser("ports", help="Print RTPS UDP discovery and user ports for ROS_DOMAIN_ID")
    p_ports.add_argument("--domain-id", type=int, default=0, help="ROS_DOMAIN_ID (default 0)")

    sub.add_parser("profiles", help="List built-in Unitree robot networking presets")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "profiles":
        print(json.dumps({k: v.to_dict() for k, v in ROBOT_PROFILES.items()}, indent=2))
        return 0

    if args.command == "ports":
        print(json.dumps(compute_rtps_ports(domain_id=args.domain_id), indent=2))
        return 0

    if args.command == "udp-probe":
        res = run_udp_probe(count=args.count)
        print(json.dumps(res, indent=2))
        return 0 if res["passed"] else 2

    if args.command == "generate-xml":
        xml_txt = generate_cyclonedds_xml(
            iface=args.iface,
            robot=args.robot,
            domain_id=args.domain_id,
            peer_ips=args.peer_ip,
        )
        if args.out:
            out_p = Path(args.out)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(xml_txt, encoding="utf-8", newline="\n")
            print(f"Wrote {out_p}")
        else:
            print(xml_txt, end="")
        return 0

    if args.command == "audit-xml":
        rep = audit_cyclonedds_xml(args.path)
        print(json.dumps(rep, indent=2))
        if args.strict and not rep["passed"]:
            return 2
        return 0

    if args.command == "diagnose":
        rep = run_diagnosis(
            robot=args.robot,
            xml_path=args.xml,
            domain_id=args.domain_id,
            subnet=args.subnet,
            probe_count=args.probe_count,
        )
        if args.json_out:
            jp = Path(args.json_out)
            jp.parent.mkdir(parents=True, exist_ok=True)
            jp.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        if args.html_out:
            hp = Path(args.html_out)
            hp.parent.mkdir(parents=True, exist_ok=True)
            hp.write_text(render_html_report(rep), encoding="utf-8")
        print(format_terminal_report(rep))
        if args.strict:
            if rep["error_count"] > 0:
                return 2
            if rep["warning_count"] > 0:
                return 1
        return 0

    return 1
