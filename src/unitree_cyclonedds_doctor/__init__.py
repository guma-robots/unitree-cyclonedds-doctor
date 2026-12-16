"""Zero-dependency ROS 2 & CycloneDDS network diagnostic CLI for Unitree robots."""

__version__ = "1.0.0"

from .diagnostics import audit_cyclonedds_xml, run_diagnosis, run_udp_probe
from .profiles import ROBOT_PROFILES, compute_rtps_ports, get_robot_profile
from .xml_gen import generate_cyclonedds_xml

__all__ = [
    "__version__",
    "ROBOT_PROFILES",
    "compute_rtps_ports",
    "get_robot_profile",
    "generate_cyclonedds_xml",
    "audit_cyclonedds_xml",
    "run_udp_probe",
    "run_diagnosis",
]
