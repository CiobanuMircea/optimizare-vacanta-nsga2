
import json
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache

MIN_DAYS = 3
MAX_DAYS = 14


@dataclass
class Vacation:
    destination_index: int
    days: int

#citim date din json
@lru_cache(maxsize=1)
def load_destinations():
    project_root = Path(__file__).resolve().parent.parent
    file_path = project_root / "data" / "destinations.json"

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["destinations"]


def create_vacation(destination_index, days):
    return Vacation(
        destination_index=destination_index,
        days=max(MIN_DAYS, min(days, MAX_DAYS))
    )
