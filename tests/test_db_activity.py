from agent.tools import summarize_activity

result = summarize_activity.invoke({
    "location": "Main Gate"
})

print(result)