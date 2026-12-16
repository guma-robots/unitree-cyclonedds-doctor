"""Official Unitree robot networking & RTPS DDS port presets."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class RobotNetProfile:
    """Network expectations and safety boundary for a Unitree platform."""

    key: str
    display_name: str
    default_robot_subnet: str
    default_robot_ips: tuple[str, ...]
    recommended_domain_id: int
    recommended_mtu: int
    recommended_rmem_bytes: int
    sdk2_notes: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


ROBOT_PROFILES: dict[str, RobotNetProfile] = {
    "g1": RobotNetProfile(
        key="g1",
        display_name="Unitree G1 / G1 EDU (29-DoF)",
        default_robot_subnet="wired-robot-lan",
        default_robot_ips=("<ROBOT_LAN_IP>",),
        recommended_domain_id=0,
        recommended_mtu=1500,
        recommended_rmem_bytes=10 * 1024 * 1024,
        sdk2_notes="Bind host PC static IP in your wired robot subnet (or pass --subnet); G1 EDU required for rt/lowcmd.",
    ),
    "go2": RobotNetProfile(
        key="go2",
        display_name="Unitree Go2 / Go2-W (EDU)",
        default_robot_subnet="wired-robot-lan",
        default_robot_ips=("<ROBOT_LAN_IP>",),
        recommended_domain_id=0,
        recommended_mtu=1500,
        recommended_rmem_bytes=10 * 1024 * 1024,
        sdk2_notes="Use wired Gigabit Ethernet on the robot LAN; Go2 AIR/PRO restrict official low-level DDS access.",
    ),
    "b2": RobotNetProfile(
        key="b2",
        display_name="Unitree B2 / B2-W / B2-Ex",
        default_robot_subnet="wired-robot-lan",
        default_robot_ips=("<ROBOT_LAN_IP>",),
        recommended_domain_id=0,
        recommended_mtu=1500,
        recommended_rmem_bytes=10 * 1024 * 1024,
        sdk2_notes="Industrial B2/B2-Ex should pin wired NIC in cyclonedds.xml to avoid Wi-Fi/Docker bridge leaks.",
    ),
    "r1": RobotNetProfile(
        key="r1",
        display_name="Unitree R1 / R1-7a",
        default_robot_subnet="wired-robot-lan",
        default_robot_ips=("<ROBOT_LAN_IP>",),
        recommended_domain_id=0,
        recommended_mtu=1500,
        recommended_rmem_bytes=10 * 1024 * 1024,
        sdk2_notes="Use wired Gigabit NIC with FragmentSize=1400B for dexterous dual-arm high-rate state.",
    ),
    "h2-x": RobotNetProfile(
        key="h2-x",
        display_name="Unitree H2 / H2-X (31-DoF Research Scope)",
        default_robot_subnet="wired-robot-lan",
        default_robot_ips=("<ROBOT_LAN_IP>",),
        recommended_domain_id=0,
        recommended_mtu=1500,
        recommended_rmem_bytes=10 * 1024 * 1024,
        sdk2_notes="Scoped to bipedal research, static showcase & custom SDK integration; use overhead gantry.",
    ),
}


def get_robot_profile(robot_key: str) -> RobotNetProfile:
    """Return normalized robot networking profile or raise ValueError."""
    norm = robot_key.strip().lower().replace("_", "-")
    if norm in ("r1-7a", "r1a"):
        norm = "r1"
    elif norm in ("h2", "h2x"):
        norm = "h2-x"
    elif norm in ("b2-ex", "b2-w"):
        norm = "b2"
    elif norm in ("go2-w",):
        norm = "go2"
    if norm not in ROBOT_PROFILES:
        valid = ", ".join(sorted(ROBOT_PROFILES))
        raise ValueError(f"Unknown robot profile '{robot_key}'. Supported: {valid}")
    return ROBOT_PROFILES[norm]


def compute_rtps_ports(domain_id: int = 0, max_participants: int = 6) -> dict[str, Any]:
    """Compute standard OMG RTPS / CycloneDDS UDP ports for a ROS_DOMAIN_ID.

    Formula: PB = 7400 + 250 * domain_id
      - Discovery multicast / metatraffic multicast: PB + 0
      - Discovery unicast participant p: PB + 10 + 2 * p
      - User-data multicast: PB + 1
      - User-data unicast participant p: PB + 11 + 2 * p
    """
    if domain_id < 0 or domain_id > 232:
        raise ValueError("domain_id must be in [0, 232] for valid UDP port range <= 65535")
    pb = 7400 + 250 * domain_id
    participants = [
        {
            "participant_index": p,
            "discovery_unicast_udp": pb + 10 + 2 * p,
            "user_unicast_udp": pb + 11 + 2 * p,
        }
        for p in range(max_participants)
    ]
    return {
        "domain_id": domain_id,
        "port_base": pb,
        "discovery_multicast_udp": pb,
        "user_multicast_udp": pb + 1,
        "multicast_group": "239.255.0.1",
        "participants": participants,
        "ufw_range_hint": f"{pb}:{pb + 11 + 2 * max(0, max_participants - 1)}/udp",
    }
