import json

reading = {
    "device_id": 7,
    "temperature_c": 41.5,
    "online": True,
    "note": None,
    "tags": ["boiler", "floor-2"],
}

text = json.dumps(reading)
print(text)
print(type(text))

back = json.loads(text)
print(back["tags"][0], type(back))

print(json.dumps(reading, indent=2))