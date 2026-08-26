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


def _require_keys(required_keys: list[str], parsed_keys: list[str]) -> None:
    """Exit with an error when required keys are absent from parsed keys."""
    required = set(required_keys)
    parsed = set(parsed_keys)

    if required.issubset(parsed):
        return

    missing = required - parsed
    print(f"Error: Missing required keys: {missing}", file=sys.stderr)
    sys.exit(1)


def _convert_and_validate_values(config_dictionary: Config) -> None:
    """Convert configuration strings and validate their basic values."""
    config_keys = list(config_dictionary.keys())
    _require_keys(REQUIRED_KEYS, config_keys)

    try:
        for key in config_keys:
            if key in ("WIDTH", "HEIGHT", "SEED"):
                config_dictionary[key] = int(config_dictionary[key])
            elif key in ("ENTRY", "EXIT"):
                x_text, y_text = config_dictionary[key].split(",")
                config_dictionary[key] = (
                    int(x_text),
                    int(y_text),
                )
            elif key == "PERFECT":
                if config_dictionary[key] == "True":
                    config_dictionary[key] = True
                elif config_dictionary[key] == "False":
                    config_dictionary[key] = False
                else:
                    raise ValueError("PERFECT must be True or False")
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        print(f"Error parsing values: {error}", file=sys.stderr)
        sys.exit(1)

    if config_dictionary["WIDTH"] <= 0:
        print("Error: WIDTH must be a positive integer", file=sys.stderr)
        sys.exit(1)
    if config_dictionary["HEIGHT"] <= 0:
        print("Error: HEIGHT must be a positive integer", file=sys.stderr)
        sys.exit(1)
    if not config_dictionary["OUTPUT_FILE"]:
        print("Error: OUTPUT_FILE cannot be empty", file=sys.stderr)
        sys.exit(1)
    maximum_loops = (
        (config_dictionary["WIDTH"] - 1)
        * (config_dictionary["HEIGHT"] - 1)
    )
    if not config_dictionary["PERFECT"] and maximum_loops < 2:
        print(
            "Error: maze dimensions cannot provide two loops when "
            "PERFECT=False",
            file=sys.stderr,
        )
        sys.exit(1)


def _validate_entry_and_exit(
    width: int,
    height: int,
    entry: Coordinate,
    exit_point: Coordinate,
) -> None:
    """Validate that entry and exit are distinct coordinates within bounds."""
    entry_x, entry_y = entry
    exit_x, exit_y = exit_point

    if not (0 <= entry_x < width and 0 <= entry_y < height):
        print("Error: ENTRY is outside the maze", file=sys.stderr)
        sys.exit(1)
    if not (0 <= exit_x < width and 0 <= exit_y < height):
        print("Error: EXIT is outside the maze", file=sys.stderr)
        sys.exit(1)
    if entry == exit_point:
        print("Error: ENTRY and EXIT must be different", file=sys.stderr)
        sys.exit(1)


def parse_config(file_name: str) -> Config:
    """Read, parse, validate, and return a maze configuration file."""
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            content = file.read()

        configs = content.splitlines()
        config_dictionary: Config = {}
        for line in configs:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, value = (part.strip() for part in line.split("=", maxsplit=1))
            if not key:
                raise ValueError("configuration key cannot be empty")
            if key in config_dictionary:
                raise ValueError(f"duplicate configuration key: {key}")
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

    _convert_and_validate_values(config_dictionary)
    _validate_entry_and_exit(
        config_dictionary["WIDTH"],
        config_dictionary["HEIGHT"],
        config_dictionary["ENTRY"],
        config_dictionary["EXIT"],
    )
    return config_dictionary
