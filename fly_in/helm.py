import time
from typing import Dict, List, Tuple

import pygame

from .algorithms.pathfinder import Pathfinder
from .simulation.world import Connection, World
from .simulation.zone import Zone
from .visualizer import Visualizer


def next_turn(world: World, pathfinder: Pathfinder) -> None:
    """
    processes the next turn of the simulation.

    args:
        world: the simulation world object.
        pathfinder: the pathfinder object for routing.
    """
    link_usage: Dict[Connection, int] = {c: 0 for c in world.connections}
    logs: List[str] = []
    moved_drones_ids = set()

    for drone in world.drones:
        if drone.current_zone is None:
            if drone.turns_remaining == 0:
                """arriving at a zone"""
                arrived_zone = drone.next_zone
                drone.current_zone = arrived_zone
                drone.next_zone = None

                if drone.current_zone:
                    drone.current_zone.drones.append(drone)

                if arrived_zone and arrived_zone.zone_type == "restricted":
                    moved_drones_ids.add(drone.id)
                    logs.append(f"D{drone.id}-{arrived_zone.name}")
            else:
                """continuing transit"""
                moved_drones_ids.add(drone.id)
                if drone.prev_zone and drone.next_zone:
                    conn = world.get_connection(
                        drone.prev_zone, drone.next_zone
                    )
                    if conn:
                        link_usage[conn] += 1
                        logs.append(f"D{drone.id}-{conn}")
                drone.turns_remaining -= 1

    pathfinder.build_heatmap()

    """prioritize drones closest to the destination to clear the path ahead"""
    ready_drones = [
        d
        for d in world.drones
        if d.current_zone is not None and d.current_zone != world.end_zone
        and d.id not in moved_drones_ids
    ]
    ready_drones.sort(
        key=lambda d: d.current_zone.score if d.current_zone else float("inf")
    )

    for drone in ready_drones:
        current = drone.current_zone
        if not current:
            continue

        raw_possibles = world.get_possible_hubs(current)
        possibles: List[Zone] = []

        for p in raw_possibles:
            in_flight_count = sum(1 for d in world.drones if d.next_zone == p)

            if len(p.drones) + in_flight_count < p.max_drones:
                conn = world.get_connection(current, p)
                if conn and link_usage[conn] >= conn.max_link_capacity:
                    continue

                possibles.append(p)

        if not possibles:
            drone.wait_time += 1
            continue

        """choose best destination"""
        """prioritize score (closest) then occupancy"""
        best_dest = min(
            possibles,
            key=lambda z: (
                z.score,
                len(z.drones) + sum(
                    1 for d in world.drones if d.next_zone == z
                ),
            )
        )

        """strict improvement avoid loops"""
        allow_equal = (current != world.start_zone) and (drone.wait_time > 1)
        if (
            best_dest.score >= current.score
            and current != world.start_zone
            and not allow_equal
        ):
            drone.wait_time += 1
            continue

        current.drones.remove(drone)
        drone.prev_zone = current
        drone.current_zone = None
        drone.next_zone = best_dest

        if best_dest.zone_type == "restricted":
            drone.turns_remaining = 0
            conn = world.get_connection(current, best_dest)
            logs.append(f"D{drone.id}-{conn}")
        else:
            drone.turns_remaining = 0
            logs.append(f"D{drone.id}-{best_dest.name}")

        drone.wait_time = 0

        conn = world.get_connection(current, best_dest)
        if conn:
            link_usage[conn] += 1

        pathfinder.build_heatmap()

    if logs:
        logs.sort(key=lambda s: int(s.split("-")[0][1:]))
        print(" ".join(logs))


def get_drone_positions(world: World) -> Dict[int, Tuple[float, float]]:
    """
    retrieves the current positions of all drones.

    args:
        world: the simulation world object.

    returns:
        Dict[int, Tuple[float, float]]:
            dictionary mapping drone ids to positions.
    """
    positions = {}
    for drone in world.drones:
        if drone.current_zone:
            positions[drone.id] = (
                float(drone.current_zone.x),
                float(drone.current_zone.y),
            )
        elif drone.prev_zone and drone.next_zone:
            if (
                drone.turns_remaining == 0
                or drone.next_zone.zone_type != "restricted"
            ):
                positions[drone.id] = (
                    float(drone.next_zone.x),
                    float(drone.next_zone.y),
                )
            else:
                px, py = drone.prev_zone.x, drone.prev_zone.y
                nx, ny = drone.next_zone.x, drone.next_zone.y
                positions[drone.id] = ((px + nx) / 2.0, (py + ny) / 2.0)
    return positions


def helm(world: World) -> None:
    """
    main loop for the simulation control with gui.

    args:
        world: the simulation world object.
    """
    pathfinder = Pathfinder(world)
    pathfinder.build_heatmap()

    vis = Visualizer(world, pathfinder)

    delay = 1.0
    running = True
    turn_count = 0
    finished = False
    while running:
        if not vis.handle_events():
            running = False
            continue

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            delay = max(0.05, delay - 0.05)
        if keys[pygame.K_DOWN]:
            delay = min(2.0, delay + 0.05)

        if not finished:
            if all(d.current_zone == world.end_zone for d in world.drones):
                finished = True
                print(f"Total score: {turn_count} turns")
                continue

            start_positions = get_drone_positions(world)

            next_turn(world, pathfinder)
            turn_count += 1

            end_positions = get_drone_positions(world)

            steps = 30
            for i in range(steps + 1):
                t = i / steps
                current_positions = {}
                for did, start_pos in start_positions.items():
                    if did in end_positions:
                        end_pos = end_positions[did]
                        cx = start_pos[0] + (end_pos[0] - start_pos[0]) * t
                        cy = start_pos[1] + (end_pos[1] - start_pos[1]) * t
                        current_positions[did] = (cx, cy)

                vis.draw(current_positions)
                if not vis.handle_events():
                    running = False
                    break
                time.sleep(delay / steps)
        else:
            vis.draw(get_drone_positions(world))
            time.sleep(0.1)

        if not running:
            break

    vis.close()


def helm_cli(world: World) -> None:
    """
    main loop for the simulation control without gui.

    args:
        world: the simulation world object.
    """
    pathfinder = Pathfinder(world)
    pathfinder.build_heatmap()

    turn_count = 0
    finished = False
    while not finished:
        if all(d.current_zone == world.end_zone for d in world.drones):
            finished = True
            import sys
            print(
                f"Total score: {turn_count} turns",
                file=sys.stderr
            )
            break

        next_turn(world, pathfinder)
        turn_count += 1
        """small delay to make output readable"""
        time.sleep(0.1)
