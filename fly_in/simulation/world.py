from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .drone import Drone
from .zone import Zone


@dataclass(unsafe_hash=True)
class Connection:
    """represents a connection between two zones"""

    zone1: Zone
    zone2: Zone
    max_link_capacity: int = 1

    def __str__(self) -> str:
        """
        returns a string representation of the connection.

        returns:
            str: the connection representation.
        """
        return f"{self.zone1.name}-{self.zone2.name}"


@dataclass
class World:
    """
    represents the simulation world,
    containing all zones, drones, and connections
    """

    nb_drones: int = 0
    start_zone: Optional[Zone] = None
    end_zone: Optional[Zone] = None
    zones: Dict[str, Zone] = field(default_factory=dict)
    connections: List[Connection] = field(default_factory=list)
    drones: List[Drone] = field(default_factory=list)

    def __str__(self) -> str:
        """
        returns a string representation of the world.

        returns:
            str: the world representation.
        """
        return (
            f"World with {len(self.zones)} zones and "
            f"{len(self.connections)} connections."
        )

    def display_debug_info(self) -> None:
        """
        prints a detailed summary of the world state.
        """
        print(f"World Summary: {self}")
        print(f"Drone Count: {self.nb_drones}")
        print(f"Drones: {self.drones}")
        print(f"Start Zone: {self.start_zone}")
        print(f"End Zone: {self.end_zone}")
        print("\nConnections:")
        for conn in self.connections:
            print(f"- {conn} (Capacity: {conn.max_link_capacity})")
        print("\nZones:")
        for _, zone in self.zones.items():
            print(
                f"- {zone} (Max Drones: {zone.max_drones}, "
                f"Type: {zone.zone_type})"
            )

    def get_possible_hubs(self, hub: Zone) -> List[Zone]:
        """
        returns connected hubs that are not full.

        args:
            hub: the hub to check neighbors for.

        returns:
            List[Zone]: a list of connected and available hubs.
        """
        possible_hubs = []
        for conn in self.connections:
            neighbor = None
            if conn.zone1 == hub:
                neighbor = conn.zone2
            elif conn.zone2 == hub:
                neighbor = conn.zone1

            if neighbor:
                if (
                    len(neighbor.drones) < neighbor.max_drones
                    and neighbor.zone_type != "blocked"
                ):
                    possible_hubs.append(neighbor)
        return possible_hubs

    def get_connection(self, zone1: Zone, zone2: Zone) -> Optional[Connection]:
        """
        finds the connection between two zones.

        args:
            zone1: the first zone.
            zone2: the second zone.

        returns:
            Optional[Connection]: the connection if found, None otherwise.
        """
        for conn in self.connections:
            if (conn.zone1 == zone1 and conn.zone2 == zone2) or (
                conn.zone1 == zone2 and conn.zone2 == zone1
            ):
                return conn
        return None
