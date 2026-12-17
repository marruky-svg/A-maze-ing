from .model import Config, ConfigError


REQUIRED_KEYS = (frozenset)(["HEIGHT",
                             "WIDTH",
                             "ENTRY",
                             "EXIT",
                             "OUTPUT_FILE",
                             "PERFECT",
                             ])


ALLOWED_KEYS = REQUIRED_KEYS | {"SEED"}


def parse_bool(key: str, val: str) -> bool:
    """Parse a string into a boolean value.


    Args:
        key: Config key name, used in error messages.
        val: Raw valie from the config file.

    Returns:
        The True or False value.

    Raises:
        ConfigError: If the string is differs of True or False values.
"""
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    raise ConfigError(f"{key} must be a boolean type, got '{val}'")


def parse_int(key: str, val: str) -> int:
    """Return the integer value of val if it's not a integer valid value, it
    will raise a ConfigError"""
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
    """Read from a configuration file the required keys:
    HEIGHT, WIDTH, ENTRY, EXIT, OUTPUT_FILE, PERFECT
    and the optional key: SEED. If The line starts with a '#'
    it will be considered a commentary.


    Args:
        file_name: Configuration file's name

    Returns:
        A dictionary with each value for the respective key

    Raises:
        ConfigError: If the file can't be found, opened or it not in UTF-8,
        if the format of pair value isn't be "KEY=VALUE",
        miss the value of any required pair, a key that is not known,
        or miss any of the required key.
"""
    def config_error(line_num: int, msg: str) -> ConfigError:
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
    """Uses the read_raw_config, that returns a raw config dictionary,
    and based on the parse the key value based on its type.


    Args:
        file_name: Name of the configuration file.

    Returns:
        A config object.

    Raises:
        ConfigError: If the read_raw_config raises a error(read its describe),
        or if any of the values aren't of the respective accepted type.
    """
    raw = read_raw_config(file_name)
    return Config(
        width=parse_int("WIDTH", raw["WIDTH"]),
        height=parse_int("HEIGHT", raw["HEIGHT"]),
        entry_coord=parse_coord("ENTRY", raw["ENTRY"]),
        exit_coord=parse_coord("EXIT", raw["EXIT"]),
        output_file=raw["OUTPUT_FILE"],
        perfect=parse_bool("PERFECT", raw["PERFECT"]),
        seed=parse_int("SEED", raw["SEED"]) if "SEED" in raw else None
    )
