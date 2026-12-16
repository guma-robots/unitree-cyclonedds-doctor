"""Human-readable terminal & zero-CDN HTML5 diagnostic report formatter."""

from __future__ import annotations

import html
from typing import Any


def format_terminal_report(report: dict[str, Any]) -> str:
    """Format diagnostic payload cleanly for terminal readability."""
    robot = report["robot"]
    udp = report["udp_probe"]
    lines = [
        f"unitree-cyclonedds-doctor v1.0.0 | Robot: {robot['display_name']} | Domain: {report['domain_id']}",
        f"Verdict: {report['verdict']} (errors={report['error_count']}, warnings={report['warning_count']})",
        f"UDP Probe: loopback={udp['loopback_received']}/{udp['loopback_sent']} avg={udp['loopback_avg_ms']}ms | multicast_ttl0={udp['multicast_ttl0_send_ok']}",
        f"RTPS Ports: discovery_mcast={report['rtps_ports']['discovery_multicast_udp']}/udp user_mcast={report['rtps_ports']['user_multicast_udp']}/udp ufw={report['rtps_ports']['ufw_range_hint']}",
        "",
        "Environment Checks:",
    ]
    for c in report["env_checks"]:
        lines.append(f"  [{c['status'].upper():4s}] {c['name']}: {c['detail']}")
        if c.get("fix"):
            lines.append(f"         fix -> {c['fix']}")
    if report.get("xml_audit"):
        xa = report["xml_audit"]
        lines.append("")
        lines.append(f"XML Audit ({xa['origin']}): valid={xa['valid_xml']} passed={xa['passed']} nics={xa['interfaces']}")
    if report["issues"]:
        lines.append("")
        lines.append("Remediation Checklist:")
        for idx, issue in enumerate(report["issues"], 1):
            lines.append(f"  {idx}. [{issue['severity'].upper()}] {issue['source']}: {issue['message']}")
            if issue.get("fix"):
                lines.append(f"     -> {issue['fix']}")
    return "\n".join(lines)


def render_html_report(report: dict[str, Any]) -> str:
    """Render a standalone zero-CDN HTML5 diagnostic report."""
    robot = report["robot"]
    verdict = report["verdict"]
    badge_color = "#10B981" if verdict == "PASS" else ("#F59E0B" if verdict == "WARN" else "#EF4444")

    rows = []
    for issue in report["issues"]:
        rows.append(
            f"<tr><td>{html.escape(issue['severity'].upper())}</td>"
            f"<td><code>{html.escape(issue['source'])}</code></td>"
            f"<td>{html.escape(issue['message'])}</td>"
            f"<td><code>{html.escape(issue.get('fix', ''))}</code></td></tr>"
        )
    if not rows:
        rows.append("<tr><td>OK</td><td>all</td><td>No configuration issues found.</td><td>Ready for Sim2Real / EDU testing.</td></tr>")

    udp = report["udp_probe"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CycloneDDS Doctor Report - {html.escape(robot['display_name'])}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background:#0F172A; color:#E2E8F0; margin:0; padding:24px; }}
  .card {{ max-width:960px; margin:0 auto; background:#1E293B; border-radius:12px; padding:24px; border:1px solid #334155; }}
  .badge {{ display:inline-block; padding:4px 12px; border-radius:999px; font-weight:700; background:{badge_color}; color:#0F172A; }}
  table {{ width:100%; border-collapse:collapse; margin-top:16px; }}
  th, td {{ border-bottom:1px solid #334155; padding:10px; text-align:left; font-size:14px; }}
  th {{ color:#94A3B8; }}
  code {{ background:#0F172A; padding:2px 6px; border-radius:4px; color:#38BDF8; }}
</style>
</head>
<body>
<div class="card">
  <h1>Unitree CycloneDDS Doctor <span class="badge">{html.escape(verdict)}</span></h1>
  <p><strong>Platform:</strong> {html.escape(robot['display_name'])} · <strong>Subnet:</strong> <code>{html.escape(robot['default_robot_subnet'])}</code> · <strong>UDP Probe:</strong> {udp['loopback_received']}/{udp['loopback_sent']} ({udp['loopback_avg_ms']} ms)</p>
  <p><strong>Recommended UFW Allow:</strong> <code>{html.escape(report['rtps_ports']['ufw_range_hint'])}</code></p>
  <table>
    <thead><tr><th>Severity</th><th>Source</th><th>Finding</th><th>Recommended Fix</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <p style="margin-top:20px;font-size:12px;color:#94A3B8;">Generated offline by unitree-cyclonedds-doctor · Companion Ecosystem: <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&amp;utm_medium=html_report&amp;utm_campaign=unitree-cyclonedds-doctor" style="color:#38BDF8;">GUMA Robots</a> · <a href="https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&amp;utm_medium=html_report&amp;utm_campaign=unitree-cyclonedds-doctor" style="color:#38BDF8;">48-Pt Used Inspection</a></p>
</div>
</body>
</html>
"""
