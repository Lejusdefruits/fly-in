from .parser import parse_map
import os
import sys
import warnings

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
warnings.filterwarnings("ignore")


def main() -> None:
    """
    main function to parse a map file and run the simulation.
    """
    args = [arg for arg in sys.argv[1:] if arg not in ("--gui", "--no-gui")]
    if args:
        map_file = args[0]
    else:
        print("Usage: python -m fly_in.main <path_to_map_file> [--no-gui]")
        print("Using default 'maps/00_subject_demo.txt' for demonstration.")
        map_file = "maps/00_subject_demo.txt"

    try:
        world = parse_map(map_file)
        if "--no-gui" not in sys.argv and world.nb_drones <= 500:
            """print("\nlaunching simulation...")"""
            from .helm import helm

            helm(world)
        else:
            """print("\nlaunching simulation (cli)...")"""
            if world.nb_drones > 5000:
                res = input(
                    f"There are {world.nb_drones} drones on this map, "
                    "which might cause lag.\n"
                    "Make sure that's not an error.\n\n"
                    "Continue y/n : "
                )
                if res.lower() != 'y':
                    raise ValueError("Reasonable choice")
            elif world.nb_drones > 500:
                print(
                    f"with {world.nb_drones} drones "
                    "no gui is a better idea\n"
                )
            from .helm import helm_cli

            helm_cli(world)

    except (ValueError, FileNotFoundError, PermissionError) as e:
        print(f"\nError parsing map: {e}")
    except KeyboardInterrupt:
        print("\nu stopped the program")


if __name__ == "__main__":
    main()
