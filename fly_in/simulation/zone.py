from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from .drone import Drone


@dataclass
class Zone:
    """represents a zone in the world simulation"""

    name: str
    x: int
    y: int
    is_start: bool = False
    is_end: bool = False
    zone_type: str = "normal"
    color: Optional[str] = None
    max_drones: int = 1
    drones: List[Drone] = field(default_factory=list)
    score: float = field(default=float("inf"), init=False)

    def __post_init__(self) -> None:
        """
        initializes the zone after creation.

        raises:
            ValueError: if max_drones < 1.
        """
        if self.max_drones < 1:
            raise ValueError("max_drones must be at least 1.")

    def __repr__(self) -> str:
        """
        returns a string representation of the zone.

        returns:
            str: the zone representation.
        """
        return (
            f"Zone(name='{self.name}', x={self.x}, y={self.y}, "
            f"is_start={self.is_start}, is_end={self.is_end}, "
            f"zone_type='{self.zone_type}', color={self.color}, "
            f"max_drones={self.max_drones}, "
            f"drones_count={len(self.drones)})"
        )

    def __hash__(self) -> int:
        """
        returns a hash value for the zone.

        returns:
            int: the hash value.
        """
        return hash(self.name)

    def __eq__(self, other: object) -> bool:
        """
        checks if two zones are equal by comparing their names.

        args:
            other: the object to compare to.

        returns:
            bool: true if equal, false otherwise.
        """
        if not isinstance(other, Zone):
            return NotImplemented
        return self.name == other.name
