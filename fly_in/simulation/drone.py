from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, ClassVar, Optional

if TYPE_CHECKING:
    from .zone import Zone


@dataclass
class Drone:
    """represents a drone in the simulation"""

    start_hub: Zone
    id: int = field(init=False)
    current_zone: Optional[Zone] = None
    next_zone: Optional[Zone] = None
    prev_zone: Optional[Zone] = None
    turns_remaining: int = 0
    wait_time: int = 0

    _next_id: ClassVar[int] = 1

    def __post_init__(self) -> None:
        """
        initializes the drone after creation.
        """
        self.id = Drone._next_id
        Drone._next_id += 1
        if self.current_zone is None:
            self.current_zone = self.start_hub

    def __repr__(self) -> str:
        """
        returns a string representation of the drone.

        returns:
            str: the string representation.
        """
        return f"Drone(id={self.id})"
