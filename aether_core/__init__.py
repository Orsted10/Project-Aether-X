"""
AETHER-X - Autonomous Evolved Threat Holistic Evaluation & Response eXtreme
"Ultimate Earth-Grade" AI Security System

Core package initialization
"""

__version__ = "1.0.0-SINGULARITY"
__author__ = "AETHER-X Development Team"
__description__ = "Ultimate Earth-Grade AI Security System"

from aether_core.core_singularity import AetherCore
from aether_core.config import AetherConfig

__all__ = [
    "AetherCore",
    "AetherConfig",
    "__version__",
]
