from agent.tools import get_alerts

result = get_alerts.invoke({
    "severity": "High"
})

print(result)