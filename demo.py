"""Print a temporary synthetic library snapshot."""

import json

from inventory import demo


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
