
from agent.tools import get_incident_report

result = get_incident_report.invoke({
    "location": "Main Gate",
    "object_type": "Person"
})

print(result)

