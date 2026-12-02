from agent.tools import search_events

result = search_events.invoke({
    "object_type": "Blue Ford F150"
})

print(result)