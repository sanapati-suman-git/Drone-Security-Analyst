
from agent.tools import search_video_observations

queries = ["Person", "SUV", "Van", "walking"]

for query in queries:
    print(f"\nSearching for: {query}")

    result = search_video_observations.invoke({
        "query": query
    })

    print(result)
