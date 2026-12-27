"""Read and convert the KEY=VALUE configuration file into a Config."""
from .model import Config, ConfigError, DEFAULT_PERFECT


REQUIRED_KEYS = (frozenset)(["HEIGHT",
                             "WIDTH",
                             "ENTRY",
                             "EXIT",
                             "OUTPUT_FILE",
                             ])


ALLOWED_KEYS = REQUIRED_KEYS | {"PERFECT", "SEED"}


def parse_bool(key: str, val: str) -> bool:
    """Parse a string into a boolean value.

    Args:
        key: Config key name, used in error messages.
        val: Raw value from the config file.

    Returns:
        True for "true" and False for "false", in any letter case.

    Raises:
        ConfigError: If the string is neither "true" nor "false".
    """
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    raise ConfigError(f"{key} must be a boolean type, got '{val}'")


def parse_int(key: str, val: str) -> int:
    """Parse a string into an integer.

    Args:
        key: Config key name, used in error messages.
        val: Raw value from the config file.

    Returns:
        The integer value.

    Raises:
        ConfigError: If the string is not a valid integer.
    """
    try:
        return int(val)
    except ValueError as e:
        raise ConfigError(f"{key} must be a integer, got '{val}'") from e


def parse_coord(key: str, coord: str) -> tuple[int, int]:
    """Parse an 'x,y' string into a tuple of two integers.

    Args:
        key: Config key name, used in error messages.
        coord: Raw value from the config file.

    Returns:
        The (x, y) coordinate.

    Raises:
        ConfigError: If the format is not 'x,y' or a part is not an integer.
    """
    coord_list = coord.split(",")
    if len(coord_list) != 2:
        raise ConfigError(f"{key}: must be in format: x,y")
    x, y = coord_list
    valid_x = parse_int(key, x)
    valid_y = parse_int(key, y)
    return (valid_x, valid_y)


def read_raw_config(file_name: str) -> dict[str, str]:
    """Read the KEY=VALUE pairs of a configuration file, as text.

    The required keys are HEIGHT, WIDTH, ENTRY, EXIT, OUTPUT_FILE and
    PERFECT, and SEED is optional. Empty lines and lines starting with
    '#' are ignored. Values are not converted here.

    Args:
        file_name: Path of the configuration file.

    Returns:
        A dictionary from each key to its raw value.

    Raises:
        ConfigError: If the file cannot be opened or is not UTF-8 text,
            if a line is not in KEY=VALUE format or has an empty value,
            if a key is unknown or repeated, or if a required key is
            missing.
    """
    def config_error(line_num: int, msg: str) -> ConfigError:
        """Build a ConfigError that names the line of the problem."""
        return ConfigError(f"Line {line_num}: {msg}")
    try:
        configs: dict[str, str] = {}
        with open(file_name) as file:
            for line_num, line in enumerate(file, 1):
                line = line.strip()
                if line.startswith("#") or not line:
                    continue
                field, sep, val = line.partition("=")
                if not sep:
                    error = "The fields must be in 'NAME=VALUE' format"
                    raise config_error(line_num, error)
                field, val = field.strip(), val.strip()
                if not val:
                    error = "The value can't be empty"
                    raise config_error(line_num, error)
                if field not in ALLOWED_KEYS:
                    error = f"Unknown key '{field}'"
                    raise config_error(line_num, error)
                if field in configs:
                    error = f"Field {field} already exists"
                    raise config_error(line_num, error)
                configs.update({field: val})
            configs_set = {key for key in configs}
            missing = REQUIRED_KEYS.difference(configs_set)
            if missing:
                txt = ", ".join(sorted(missing))
                raise ConfigError(f"Missing field(s): {txt}")
            return configs
    except UnicodeDecodeError as e:
        raise ConfigError(f"Reading file error: {e.reason}") from e
    except OSError as e:
        raise ConfigError(f"Opening file error: {e.strerror}") from e


def parse_config(file_name: str) -> Config:
    """Read, convert and validate a configuration file.

    Args:
        file_name: Path of the configuration file.

    Returns:
        A valid Config.

    Raises:
        ConfigError: If the file cannot be read (see read_raw_config), if
            a value has the wrong type, or if the values are inconsistent
            (see Config).
    """
    raw = read_raw_config(file_name)
    return Config(
        width=parse_int("WIDTH", raw["WIDTH"]),
        height=parse_int("HEIGHT", raw["HEIGHT"]),
        entry_coord=parse_coord("ENTRY", raw["ENTRY"]),
        exit_coord=parse_coord("EXIT", raw["EXIT"]),
        output_file=raw["OUTPUT_FILE"],
        perfect=(parse_bool("PERFECT", raw["PERFECT"])
                 if "PERFECT" in raw else DEFAULT_PERFECT),
        seed=parse_int("SEED", raw["SEED"]) if "SEED" in raw else None
    )
