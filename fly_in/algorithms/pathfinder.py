from typing import Dict, List, Tuple

from ..simulation.world import World
from ..simulation.zone import Zone


class Pathfinder:
    """handles the pathfinding logic using an inverse dijkstra approach"""

    def __init__(self, world: World):
        self.world = world
        self.heatmap: Dict[str, float] = {}

    def _calculate_zone_cost(self, zone: Zone) -> float:
        """
        calculates the cost of entering a zone based on type and congestion.

        args:
            zone: the zone to calculate cost for.

        returns:
            float: the calculated cost.
        """
        enter_turns = 1.0
        enter_penalty = 0.1
        if zone.zone_type == "restricted":
            enter_turns = 1.6
            enter_penalty = 0.0
        elif zone.zone_type == "priority":
            enter_turns = 1.0
            enter_penalty = 0.0

        occupancy = (self.world.nb_drones / zone.max_drones) / \
            self.world.nb_drones
        if zone.max_drones > 0:
            count = len(zone.drones)
            for d in self.world.drones:
                if d.next_zone == zone:
                    count += 1
            occupancy += count / zone.max_drones * 2

        conn_cost = 0.0
        nb_conns = 0
        for connection in self.world.connections:
            if (
                connection.zone1.name == zone.name
                or connection.zone2.name == zone.name
            ):
                nb_conns += 1
                conn_cost += 12 / connection.max_link_capacity
        conn_cost /= nb_conns

        w_turns = 1.0
        w_penalty = 1.0
        w_congestion = 0.0

        return (
            (enter_turns * w_turns)
            + (enter_penalty * w_penalty)
            + (occupancy * w_congestion)
            + conn_cost
        )

    def build_heatmap(self) -> None:
        """
        calculates the score required from every zone to the end_zone.
        """
        if not self.world.end_zone:
            return

        end_cost = self._calculate_zone_cost(self.world.end_zone)
        """initialize queue with end zone"""
        queue: List[Tuple[float, str]] = [
            (end_cost, self.world.end_zone.name)]
        self.heatmap = {self.world.end_zone.name: end_cost}
        self.world.end_zone.score = end_cost

        adjacency: Dict[str, List[Zone]] = {
            name: [] for name in self.world.zones}
        for conn in self.world.connections:
            adjacency[conn.zone1.name].append(conn.zone2)
            adjacency[conn.zone2.name].append(conn.zone1)

        while queue:
            queue.sort(key=lambda x: x[0])
            current_cost, current_name = queue.pop(0)

            if current_cost > self.heatmap.get(current_name, float("inf")):
                continue

            for neighbor in adjacency[current_name]:
                if neighbor.zone_type == "blocked":
                    continue

                step_cost = self._calculate_zone_cost(neighbor)
                new_score = current_cost + step_cost

                if new_score < self.heatmap.get(neighbor.name, float("inf")):
                    self.heatmap[neighbor.name] = new_score
                    neighbor.score = new_score
                    queue.append((new_score, neighbor.name))
