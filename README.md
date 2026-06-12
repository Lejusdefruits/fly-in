*This project has been created as part of the 42 curriculum by jubrouss.*

# Fly-in : Drone Fleet Routing Simulator

## Description
Fly-in is a simulation project focused on logistics and algorithmic optimization. The main task is to design an efficient routing system to guide a fleet of drones from a single start base to a final destination through a network of interconnected zones.

The main objective is to move all drones to the end zone using the **minimum possible simulation turns**, while respecting a complex set of rules, constraints, and optimization goals. The project challenges our skills in graph theory, pathfinding algorithms, concurrency management, and object-oriented design.

## Instructions

A `Makefile` is provided to automate common tasks.

1. **Install dependencies:**
   ```bash
   make install
   ```
2. **Run the simulation:**
   ```bash
   make run
   # or
   python -m fly_in.main <path/to/map_file.txt>
   ```
3. **Run in debug mode:**
   ```bash
   make debug
   ```
4. **Check code style and types:**
   ```bash
   make lint
   ```

## Algorithm Strategy
Our approach is based on a variant of the Dijkstra/A* pathfinding algorithm, adapted for a multi-agent system. Instead of finding a single shortest path, our algorithm:
1. **Pathfinding**: We use a cost function that takes into account not only distance but also zone types (`restricted`, `priority`) and the current network congestion.
2. **Planning and Prioritization**: Drones are assigned priorities to optimize parallel movement.
3. **Deadlock Avoidance**: To prevent deadlocks, we implemented a detection mechanism that ensures drones do not block each other in narrow corridors.

## Visual Representation
The simulation can be visualized directly.
* **Colors**: Zones are displayed with their specified colors.
* **Drone Status**: Drones are represented by `D<ID>`.
* The display updates every turn to provide a live view of the drone fleet's progress.

## Resources
* [PEP 257 -- Docstring Conventions](https://peps.python.org/pep-0257/)
* [MyPy Documentation](https://mypy.readthedocs.io/en/stable/)
* [Dijkstra's Algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
