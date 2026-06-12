import colorsys
import math
from typing import Dict, Optional, Tuple

import pygame

from .algorithms.pathfinder import Pathfinder
from .simulation.world import World


class Visualizer:
    """visualizer class for the simulation"""

    def __init__(
        self,
        world: World,
        pathfinder: Optional[Pathfinder] = None,
    ):
        """initializes the visualizer with world and pathfinder"""
        self.world = world
        self.pathfinder = pathfinder
        self.padding = 60

        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.width, self.height = self.screen.get_size()
        pygame.display.set_caption("Fly-in Simulation")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("monospace", 14, bold=True)
        self.small_font = pygame.font.SysFont("monospace", 12)
        self.show_heatmap = True

        self.scale_x, self.scale_y, self.offset_x, self.offset_y = (
            self._calculate_scale()
        )

    def _calculate_scale(self) -> Tuple[float, float, int, int]:
        """
        calculates the scale factors for rendering

        returns:
            Tuple[float, float, int, int]:
                scale_x, scale_y, offset_x, offset_y.
        """
        if not self.world.zones:
            return 1.0, 1.0, 0, 0

        xs = [z.x for z in self.world.zones.values()]
        ys = [z.y for z in self.world.zones.values()]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        range_x = max_x - min_x if max_x != min_x else 1
        range_y = max_y - min_y if max_y != min_y else 1

        avail_w = self.width - 2 * self.padding
        avail_h = self.height - 2 * self.padding

        scale_x = avail_w / range_x
        scale_y = avail_h / range_y

        return scale_x, scale_y, min_x, min_y

    def _to_screen(self, x: float, y: float) -> Tuple[int, int]:
        """
        converts world coordinates to screen coordinates

        args:
            x: x coordinate in the world.
            y: y coordinate in the world.

        returns:
            Tuple[int, int]: screen coordinates.
        """
        sx = int((x - self.offset_x) * self.scale_x) + self.padding
        sy = int((y - self.offset_y) * self.scale_y) + self.padding
        return sx, sy

    def _draw_grid(self) -> None:
        """
        draws a background grid.
        """
        grid_color = (30, 35, 45)
        cell_size = 40
        for x in range(0, self.width, cell_size):
            pygame.draw.line(self.screen, grid_color, (x, 0), (x, self.height))
        for y in range(0, self.height, cell_size):
            pygame.draw.line(self.screen, grid_color, (0, y), (self.width, y))

    def _get_drone_color(self, drone_id: int) -> Tuple[int, int, int]:
        """
        Gets the color of a drone based on its id.

        args:
            drone_id: the drone identifier.

        returns:
            Tuple[int, int, int]: an rgb color tuple
        """
        hue = (drone_id * 0.618033988749895) % 1.0
        r, g, b = colorsys.hsv_to_rgb(hue, 0.75, 0.95)
        return int(r * 255), int(g * 255), int(b * 255)

    def draw(
        self,
        drone_positions: Optional[Dict[int, Tuple[float, float]]] = None
    ) -> None:
        """
        Renders the current state of the world

        args:
            drone_positions: optional map of drone ids to positions.
        """
        self.screen.fill((15, 18, 25))
        self._draw_grid()

        for conn in self.world.connections:
            start = self._to_screen(conn.zone1.x, conn.zone1.y)
            end = self._to_screen(conn.zone2.x, conn.zone2.y)

            pygame.draw.line(self.screen, (40, 70, 100), start, end, 4)
            pygame.draw.line(self.screen, (100, 150, 200), start, end, 1)

            mid_x = (start[0] + end[0]) // 2
            mid_y = (start[1] + end[1]) // 2

            dist = (
                (conn.zone1.x - conn.zone2.x) ** 2 +
                (conn.zone1.y - conn.zone2.y) ** 2
            ) ** 0.5
            info_text = f"C:{conn.max_link_capacity} D:{int(dist)}"

            text_surf = self.small_font.render(
                info_text, True, (150, 200, 255))
            bg_rect = text_surf.get_rect(center=(mid_x, mid_y))
            bg_rect.inflate_ip(8, 4)

            s = pygame.Surface((bg_rect.width, bg_rect.height))
            s.set_alpha(200)
            s.fill((10, 10, 15))
            self.screen.blit(s, bg_rect.topleft)
            self.screen.blit(
                text_surf, text_surf.get_rect(center=(mid_x, mid_y)))

        for zone in self.world.zones.values():
            pos = self._to_screen(zone.x, zone.y)

            base_color = (200, 200, 200)
            if zone.is_start:
                base_color = (50, 255, 50)
            elif zone.is_end:
                base_color = (255, 50, 50)
            elif zone.color:
                try:
                    c = pygame.Color(zone.color)
                    base_color = (c.r, c.g, c.b)
                except ValueError:
                    pass

            glow_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*base_color, 40), (30, 30), 25)
            self.screen.blit(glow_surf, (pos[0] - 30, pos[1] - 30))

            pygame.draw.circle(self.screen, (20, 20, 25), pos, 18)
            pygame.draw.circle(self.screen, base_color, pos, 18, 2)

            if zone.max_drones > 0 and zone.drones:
                ratio = min(1.0, len(zone.drones) / zone.max_drones)
                pygame.draw.circle(self.screen, base_color,
                                   pos, int(14 * ratio))

            name_surf = self.font.render(zone.name, True, (255, 255, 255))
            name_rect = name_surf.get_rect(midbottom=(pos[0], pos[1] - 25))

            bg_name = pygame.Surface(
                (name_rect.width + 8, name_rect.height + 4))
            bg_name.set_alpha(180)
            bg_name.fill((0, 0, 0))
            self.screen.blit(bg_name, (name_rect.x - 4, name_rect.y - 2))
            self.screen.blit(name_surf, name_rect)

            status_text = f"{len(zone.drones)}/{zone.max_drones}"
            count_color = (255, 255, 255)
            if len(zone.drones) >= zone.max_drones:
                count_color = (255, 100, 100)

            count_surf = self.small_font.render(status_text, True, count_color)
            count_rect = count_surf.get_rect(center=pos)
            self.screen.blit(count_surf, count_rect)

            if zone.zone_type != "normal":
                type_surf = self.small_font.render(
                    zone.zone_type.upper(), True, (255, 200, 100)
                )
                type_rect = type_surf.get_rect(midtop=(pos[0], pos[1] + 25))
                self.screen.blit(type_surf, type_rect)

        for drone in self.world.drones:
            d_pos = None
            if drone_positions and drone.id in drone_positions:
                wx, wy = drone_positions[drone.id]
                d_pos = self._to_screen(wx, wy)
            elif drone.current_zone:
                d_pos = self._to_screen(
                    drone.current_zone.x, drone.current_zone.y)
            elif drone.prev_zone and drone.next_zone:
                start = self._to_screen(drone.prev_zone.x, drone.prev_zone.y)
                end = self._to_screen(drone.next_zone.x, drone.next_zone.y)
                if drone.turns_remaining == 0:
                    d_pos = end
                else:
                    d_pos = ((start[0] + end[0]) // 2,
                             (start[1] + end[1]) // 2)

            if d_pos:
                """tighter spread to keep drones visually on paths/hubs"""
                angle = drone.id * 1.7
                radius = 2 + (drone.id % 3) * 3
                off_x = math.cos(angle) * radius
                off_y = math.sin(angle) * radius
                final_pos = (int(d_pos[0] + off_x), int(d_pos[1] + off_y))

                color = self._get_drone_color(drone.id)
                pygame.draw.circle(self.screen, color, final_pos, 9)
                pygame.draw.circle(
                    self.screen, (255, 255, 255), final_pos, 9, 1)

                id_surf = self.small_font.render(
                    str(drone.id), True, (0, 0, 0))
                self.screen.blit(id_surf, id_surf.get_rect(center=final_pos))

        if self.show_heatmap and self.pathfinder:
            for zone_name, score_data in self.pathfinder.heatmap.items():
                if zone_name not in self.world.zones:
                    continue
                zone = self.world.zones[zone_name]
                pos = self._to_screen(zone.x, zone.y)

                val = score_data
                if isinstance(val, float):
                    score_text = f"H:{val:.1f}"
                else:
                    score_text = f"H:{val}"

                text_surf = self.small_font.render(
                    score_text, True, (100, 255, 100))
                bg_rect = text_surf.get_rect(
                    topleft=(pos[0] + 15, pos[1] - 25))
                bg_rect.inflate_ip(4, 2)

                pygame.draw.rect(self.screen, (0, 0, 0), bg_rect)
                pygame.draw.rect(self.screen, (100, 255, 100), bg_rect, 1)
                self.screen.blit(text_surf, bg_rect.move(2, 1))

        pygame.display.flip()

    def handle_events(self) -> bool:
        """
        handles pygame events (only esc and h for debug)

        returns:
            bool: false if window closes, true otherwise.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_h:
                    self.show_heatmap = not self.show_heatmap
        return True

    def close(self) -> None:
        """
        closes the visualizer window.
        """
        pygame.quit()
