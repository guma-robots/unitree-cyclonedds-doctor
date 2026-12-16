from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from unitree_cyclonedds_doctor import (  # noqa: E402
    audit_cyclonedds_xml,
    compute_rtps_ports,
    generate_cyclonedds_xml,
    get_robot_profile,
    run_diagnosis,
    run_udp_probe,
)
from unitree_cyclonedds_doctor.cli import main  # noqa: E402
from unitree_cyclonedds_doctor.diagnostics import _resolve_cyclonedds_uri, inspect_ros_env  # noqa: E402


def test_robot_profile_aliases():
    assert get_robot_profile("G1").key == "g1"
    assert get_robot_profile("r1_7a").key == "r1"
    assert get_robot_profile("B2-Ex").key == "b2"
    assert get_robot_profile("H2X").key == "h2-x"


def test_rtps_port_math_domain_zero():
    ports = compute_rtps_ports(domain_id=0, max_participants=3)
    assert ports["port_base"] == 7400
    assert ports["discovery_multicast_udp"] == 7400
    assert ports["user_multicast_udp"] == 7401
    assert ports["participants"][0]["discovery_unicast_udp"] == 7410
    assert ports["participants"][0]["user_unicast_udp"] == 7411


def test_generate_and_audit_good_xml():
    xml_txt = generate_cyclonedds_xml(iface="enp3s0", robot="g1", domain_id=0)
    rep = audit_cyclonedds_xml(xml_txt)
    assert rep["valid_xml"] is True
    assert rep["passed"] is True
    assert rep["interfaces"] == ["enp3s0"]
    assert rep["findings"] == []


def test_generate_unicast_peer_xml():
    xml_txt = generate_cyclonedds_xml(iface="eth0", robot="b2", peer_ips=["198.51.100.10"])
    rep = audit_cyclonedds_xml(xml_txt)
    assert rep["passed"] is True
    assert rep["allow_multicast"] == "false"
    assert rep["peers"] == ["198.51.100.10"]


def test_audit_catches_bad_sample_xml():
    bad_path = ROOT / "examples" / "sample_cyclonedds_bad.xml"
    rep = audit_cyclonedds_xml(bad_path)
    codes = {f["code"] for f in rep["findings"]}
    assert rep["passed"] is False
    assert "SUSPECT_NIC" in codes
    assert "MULTICAST_OFF_NO_PEERS" in codes
    assert "OVERSIZE_MESSAGE" in codes


def test_env_pitfall_detection_and_windows_uri(tmp_path: Path):
    good_xml = tmp_path / "cyclonedds.xml"
    good_xml.write_text(generate_cyclonedds_xml(iface="eth0", robot="g1"), encoding="utf-8")
    resolved = _resolve_cyclonedds_uri(f"file://{good_xml.as_posix()}")
    assert resolved is not None and resolved.exists()

    checks = inspect_ros_env(
        env={
            "RMW_IMPLEMENTATION": "rmw_fastrtps_cpp",
            "ROS_LOCALHOST_ONLY": "1",
            "ROS_AUTOMATIC_DISCOVERY_RANGE": "LOCALHOST",
            "ROS_DOMAIN_ID": "0",
            "CYCLONEDDS_URI": f"file://{good_xml.as_posix()}",
        }
    )
    by_name = {c["name"]: c for c in checks}
    assert by_name["RMW_IMPLEMENTATION"]["status"] == "error"
    assert by_name["ROS_LOCALHOST_ONLY"]["status"] == "error"
    assert by_name["ROS_AUTOMATIC_DISCOVERY_RANGE"]["status"] == "error"
    assert by_name["CYCLONEDDS_URI"]["status"] == "ok"


def test_host_local_udp_probe():
    res = run_udp_probe(count=3)
    assert res["passed"] is True
    assert res["loopback_received"] == 3
    assert res["loopback_avg_ms"] is not None


def test_run_diagnosis_payload():
    good_path = ROOT / "examples" / "sample_cyclonedds_g1_good.xml"
    rep = run_diagnosis(
        robot="g1",
        xml_path=good_path,
        env={"RMW_IMPLEMENTATION": "rmw_cyclonedds_cpp", "ROS_DOMAIN_ID": "0", "CYCLONEDDS_URI": str(good_path)},
        probe_count=2,
    )
    assert rep["schema"] == "guma_cyclonedds_doctor/1.0"
    assert rep["udp_probe"]["passed"] is True
    assert rep["xml_audit"]["passed"] is True


def test_cli_generate_audit_and_strict_exit_codes(tmp_path: Path, capsys):
    out_xml = tmp_path / "g1.xml"
    assert main(["generate-xml", "--iface", "eth0", "--robot", "g1", "--out", str(out_xml)]) == 0
    assert out_xml.exists()
    assert main(["audit-xml", str(out_xml), "--strict"]) == 0
    capsys.readouterr()

    bad_path = ROOT / "examples" / "sample_cyclonedds_bad.xml"
    assert main(["audit-xml", str(bad_path), "--strict"]) == 2
    out = capsys.readouterr().out
    assert "MULTICAST_OFF_NO_PEERS" in out


def test_cli_diagnose_writes_json_and_html(tmp_path: Path):
    good_path = ROOT / "examples" / "sample_cyclonedds_g1_good.xml"
    json_out = tmp_path / "diag.json"
    html_out = tmp_path / "diag.html"
    rc = main(["diagnose", "--robot", "r1", "--xml", str(good_path), "--json", str(json_out), "--html", str(html_out)])
    assert rc == 0
    payload = json.loads(json_out.read_text(encoding="utf-8"))
    assert payload["robot"]["key"] == "r1"
    assert "Unitree CycloneDDS Doctor" in html_out.read_text(encoding="utf-8")
