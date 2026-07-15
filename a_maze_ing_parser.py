import sys


def ft_check_mandatory_keys(list1: list[str], list2: list[str]) -> None:
    set_list1 = set(list1)
    set_list2 = set(list2)
    if not (set_list1.issubset(set_list2)):
        print("Error", file=sys.stderr)
        sys.exit(1)


def ft_typing_config(config_dictionary) -> None:
    required_keys: list[str] = ["WIDTH", "HEIGHT", "ENTRY",
                                "EXIT", "OUTPUT_FILE", "PERFECT"]
    new_list: list[str] = list(config_dictionary.keys())
    ft_check_mandatory_keys(required_keys, new_list)
    try:
        for i in new_list:
            if i in ["WIDTH", "HEIGHT"]:
                if int(config_dictionary[i]) <= 0:
                    raise Exception
                config_dictionary[i] = int(config_dictionary[i])
            elif i in ["ENTRY", "EXIT"]:
                a = config_dictionary[i].split(",")
                if len(a) != 2:
                    raise Exception
                elif int(a[0]) < 0 or int(a[1]) < 0:
                    raise Exception
                config_dictionary[i] = (int(a[0]), int(a[1]))
            elif i in ["WIN_WIDTH", "WIN_HEIGHT"]:
                config_dictionary[i] = int(config_dictionary[i])
            elif i == "PERFECT":
                if config_dictionary[i] == "True":
                    config_dictionary[i] = True
                else:
                    config_dictionary[i] = False
    except Exception as e:
        print(f"Error parsing values: {e}", file=sys.stderr)
        sys.exit(1)


def ft_parser(file_name) -> dict:

    try:
        with open(file_name, "r") as file:
            content = file.read()
        configs = content.splitlines()
        config_dictionary = {}
        for i in configs:
            i = i.strip()
            if len(i) == 0 or i.startswith("#"):
                continue
            a = i.split("=")
            if len(a) != 2:
                raise Exception
            config_dictionary.update({a[0]: a[1]})
    except Exception as e:
        print(f"There is an error: {e}", file=sys.stderr)
        sys.exit(1)
    ft_typing_config(config_dictionary)
    return config_dictionary
