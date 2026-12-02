from agent.analyst_agent import ask_security_agent

THREAD_ID = "memory-test-session"

if __name__ == "__main__":

    print("\nQUESTION 1")
    response1 = ask_security_agent(
        "Investigate the alert for restricted_test.mp4. "
        "Tell me the alert ID, severity, location and timestamp.",
        thread_id=THREAD_ID
    )
    print(response1)

    print("\nQUESTION 2 - FOLLOW-UP")
    response2 = ask_security_agent(
        "What was the alert ID you just investigated? "
        "Also explain why that alert was generated.",
        thread_id=THREAD_ID
    )
    print(response2)