from agent.tools import get_vehicle_timeline

result = get_vehicle_timeline.invoke({
    "vehicle_name": "Blue Ford F150"
})

print(result)