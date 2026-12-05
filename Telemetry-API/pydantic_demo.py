from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Reading(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_name: Annotated[str, Field(min_length=3, max_length=20)]
    value: float
    sample_count: Annotated[int, Field(ge=1, le=100)] = 1


def try_it(label, data):
    print(f"--- {label}: {data}")
    try:
        reading = Reading(**data)
        print("OK ", reading)
    except ValidationError as error:
        for problem in error.errors():
            print("BAD", problem["loc"], problem["type"], "-", problem["msg"])


try_it("valid", {"device_name": "Boiler", "value": 41.5})
try_it("string number is converted", {"device_name": "Boiler", "value": "41.5"})
try_it("bad number", {"device_name": "Boiler", "value": "hot"})
try_it("missing field", {"device_name": "Boiler"})
try_it("too short", {"device_name": "ab", "value": 1})
try_it("wrong type", {"device_name": 123, "value": 1})
try_it("out of range", {"device_name": "Boiler", "value": 1, "sample_count": 0})
try_it("extra field", {"device_name": "Boiler", "value": 1, "sampel_count": 5})
try_it("several problems at once", {"device_name": "x", "value": "hot", "sample_count": 500})