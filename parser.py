import sys
from typing import Any

Config = dict[str, Any]
Coordinate = tuple[int, int]
REQUIRED_KEYS = [
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
]


def ft_list_comprehension(list1: list[str], list2: list[str]) -> None:
    set_list1 = set(list1)
    set_list2 = set(list2)

    if set_list1.issubset(set_list2):
        return

    missing = set_list1 - set_list2
    print(f"Error: Missing required keys: {missing}", file=sys.stderr)
    sys.exit(1)


def ft_typing_config(config_dictionary: Config) -> None:
    config_keys = list(config_dictionary.keys())
    ft_list_comprehension(REQUIRED_KEYS, config_keys)

    try:
        for key in config_keys:
            if key in ("WIDTH", "HEIGHT"):
                config_dictionary[key] = int(config_dictionary[key])
            elif key in ("ENTRY", "EXIT"):
                coordinates = config_dictionary[key].split(",")
                config_dictionary[key] = (
                    int(coordinates[0]),
                    int(coordinates[1]),
                )
            elif key == "PERFECT":
                if config_dictionary[key] == "True":
                    config_dictionary[key] = True
                else:
                    config_dictionary[key] = False
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        print(f"Error parsing values: {error}", file=sys.stderr)
        sys.exit(1)


def ft_check_entry_and_exit(
    width: int,
    height: int,
    entry: Coordinate,
    exit_point: Coordinate,
) -> None:
    if entry[0] > width or entry[1] > height:
        print("Entry point is not in the maze", file=sys.stderr)
        sys.exit(1)
    if exit_point[0] > width or exit_point[1] > height:
        print("Exit point is not in the maze", file=sys.stderr)
        sys.exit(1)


def ft_parser(file_name: str) -> Config:
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            content = file.read()

        configs = content.splitlines()
        config_dictionary: Config = {}
        for line in configs:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, value = line.split("=", maxsplit=1)
            config_dictionary[key] = value
    except FileNotFoundError:
        print(
            f"Error: Configuration file '{file_name}' not found",
            file=sys.stderr,
        )
        sys.exit(1)
    except (OSError, ValueError) as error:
        print(f"Error reading configuration: {error}", file=sys.stderr)
        sys.exit(1)

    ft_typing_config(config_dictionary)
    ft_check_entry_and_exit(
        config_dictionary["WIDTH"],
        config_dictionary["HEIGHT"],
        config_dictionary["ENTRY"],
        config_dictionary["EXIT"],
    )
    return config_dictionary
