
from agent.tools import (
    get_drone_telemetry,
    get_drone_flight_path
)

print("\n--- TELEMETRY AT 12 SECONDS ---")
print(get_drone_telemetry.invoke({
    "timestamp_seconds": 12
}))

print("\n--- COMPLETE DRONE FLIGHT PATH ---")
result = get_drone_flight_path.invoke({})
print(result)
