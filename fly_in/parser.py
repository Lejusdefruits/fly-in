import re
from typing import Dict, List, Optional, Set

from .simulation.drone import Drone
from .simulation.world import Connection, World
from .simulation.zone import Zone


def _parse_metadata(metadata_str: Optional[str]) -> Dict[str, str]:
    """parses a metadata string like '[key1=val1 key2=val2]' into a dict"""
    metadata: Dict[str, str] = {}
    if not metadata_str:
        return metadata

    pairs = re.findall(r"(\w+)=([^\]\s]+)", metadata_str)
    for key, value in pairs:
        metadata[key] = value
    return metadata


def parse_map(file_name: str) -> World:
    """parses a map file and returns a world object"""
    with open(file_name, "r") as f:
        raw_lines = [
            (i, line.strip())
            for i, line in enumerate(f, 1)
            if line.strip() and not line.startswith("#")
        ]

    if not raw_lines:
        raise ValueError("Error: Empty map file.")

    world = World()

    first_line_num, first_line = raw_lines[0]
    if ":" not in first_line:
        raise ValueError(
            f"Line {first_line_num}: The first line must define nb_drones."
        )

    line_type, content = [part.strip() for part in first_line.split(":", 1)]
    if line_type.lower() != "nb_drones":
        raise ValueError(
            f"Line {first_line_num}: The first line must define nb_drones."
        )

    try:
        world.nb_drones = int(content)
        if world.nb_drones <= 0:
            raise ValueError()
    except ValueError:
        raise ValueError(
            f"Line {first_line_num}: nb_drones must be a positive integer."
        )

    for line_num, line in raw_lines[1:]:
        if ":" not in line:
            raise ValueError(f"Line {line_num}: Invalid syntax, missing ':'.")

        line_type, content = [part.strip() for part in line.split(":", 1)]

        if line_type.lower() in ["start_hub", "end_hub", "hub"]:
            parts = content.split()
            if len(parts) < 3:
                raise ValueError(
                    f"Line {line_num}: Invalid zone definition."
                )

            name = parts[0]
            if "-" in name:
                raise ValueError(
                    f"Line {line_num}: Zone names cannot contain dashes '-'."
                )
            if name in world.zones:
                raise ValueError(
                    f"Line {line_num}: Duplicate zone name found: {name}")

            try:
                x = int(parts[1])
                y = int(parts[2])
            except ValueError:
                raise ValueError(
                    f"Line {line_num}: Invalid coordinates in zone definition."
                )

            md_start = content.find("[")
            metadata_str = content[md_start:] if md_start != -1 else None
            metadata = _parse_metadata(metadata_str)

            is_end = line_type.lower() == "end_hub"

            try:
                max_drones = int(metadata.get("max_drones", 1))
                if max_drones <= 0:
                    raise ValueError()
            except ValueError:
                raise ValueError(
                    f"Line {line_num}: max_drones must be a positive integer."
                )

            if is_end:
                max_drones = 999999

            zone_type = metadata.get("zone", "normal")
            types_allowed = ["normal", "blocked", "restricted", "priority"]
            if zone_type not in types_allowed:
                raise ValueError(
                    f"Line {line_num}: Invalid zone type '{zone_type}'."
                )

            zone = Zone(
                name=name,
                x=x,
                y=y,
                is_start=(line_type.lower() == "start_hub"),
                is_end=is_end,
                zone_type=zone_type,
                color=metadata.get("color"),
                max_drones=max_drones,
            )
            world.zones[name] = zone
            if zone.is_start:
                if world.start_zone is not None:
                    raise ValueError(
                        f"Line {line_num}: Multiple start_hub definitions."
                    )
                world.start_zone = zone
            if zone.is_end:
                if world.end_zone is not None:
                    raise ValueError(
                        f"Line {line_num}: Multiple end_hub definitions."
                    )
                world.end_zone = zone

    if world.start_zone is None:
        raise ValueError("Error: No start_hub found.")
    if world.end_zone is None:
        raise ValueError("Error: No end_hub found.")

    seen_connections = set()

    for line_num, line in raw_lines[1:]:
        line_type, content = [part.strip() for part in line.split(":", 1)]

        if line_type.lower() == "connection":
            parts = content.split()
            if not parts:
                raise ValueError(
                    f"Line {line_num}: Invalid connection definition."
                )
            hub_names_part = parts[0]
            if len(parts) > 1:
                metadata_str = content[len(hub_names_part):].strip()
            else:
                metadata_str = None

            hub_names = hub_names_part.split("-")
            if len(hub_names) != 2:
                raise ValueError(
                    f"Line {line_num}: Malformed connection, "
                    "exactly one '-' expected."
                )

            zone1_name, zone2_name = hub_names[0], hub_names[1]

            zone1 = world.zones.get(zone1_name)
            zone2 = world.zones.get(zone2_name)

            if not zone1 or not zone2:
                raise ValueError(
                    f"Line {line_num}: Connection uses an undefined zone."
                )

            conn_keys = frozenset([zone1_name, zone2_name])
            if conn_keys in seen_connections:
                raise ValueError(
                    f"Line {line_num}: Duplicate connection found."
                )
            seen_connections.add(conn_keys)

            metadata = _parse_metadata(metadata_str)
            try:
                max_cap = int(metadata.get("max_link_capacity", 1))
                if max_cap <= 0:
                    raise ValueError()
            except ValueError:
                raise ValueError(
                    f"Line {line_num}: max_link_capacity "
                    "must be a positive integer."
                )

            world.connections.append(
                Connection(zone1, zone2, max_link_capacity=max_cap)
            )
        elif line_type.lower() not in ["start_hub", "end_hub", "hub"]:
            raise ValueError(
                f"Line {line_num}: Unknown definition type '{line_type}'."
            )

    adjacency: Dict[str, List[str]] = {name: [] for name in world.zones}
    for conn in world.connections:
        adjacency[conn.zone1.name].append(conn.zone2.name)
        adjacency[conn.zone2.name].append(conn.zone1.name)

    queue: List[str] = [world.start_zone.name]
    visited: Set[str] = {world.start_zone.name}

    while queue:
        current_name = queue.pop(0)
        for neighbor in adjacency[current_name]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

    if world.end_zone.name not in visited:
        raise ValueError("Error: End zone is not reachable from start zone.")

    if len(visited) != len(world.zones):
        unreachable = set(world.zones.keys()) - visited
        if any(world.zones[z].zone_type != "blocked" for z in unreachable):
            real_unreachable = [
                z for z in unreachable
                if world.zones[z].zone_type != "blocked"
            ]
            raise ValueError(
                f"Error: Unreachable zones found: "
                f"{', '.join(real_unreachable)}"
            )

    for _ in range(world.nb_drones):
        drone = Drone(start_hub=world.start_zone)
        world.drones.append(drone)
    if world.start_zone:
        world.start_zone.drones.extend(world.drones)

    return world


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        test_map = sys.argv[1]
    else:
        print("Usage: python -m fly_in.parser <path_to_map_file>")
        print("Using default 'maps/01.txt' for demonstration.")
        test_map = "maps/01.txt"

    try:
        parsed_world = parse_map(test_map)
        print(f"\nSuccessfully parsed '{test_map}'")
        print("=" * 20)
        parsed_world.display_debug_info()

    except (ValueError, FileNotFoundError, PermissionError) as e:
        print(f"\nError parsing map: {e}")
