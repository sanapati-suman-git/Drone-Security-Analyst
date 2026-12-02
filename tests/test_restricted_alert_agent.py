from agent.analyst_agent import ask_security_agent

if __name__ == "__main__":
    question = """
    Investigate the security alerts for restricted_test.mp4.

    Retrieve the alerts and explain:
    1. What happened?
    2. What is the severity and alert rule?
    3. Which frame and timestamp are involved?
    4. Why was this alert generated?
    5. Is this a simulated test scenario or a verified real-world incident?

    Use the database evidence. Do not invent additional events.
    """

    response = ask_security_agent(
        question,
        thread_id="restricted-zone-investigation"
    )

    print("\nGEMINI SECURITY INVESTIGATION")
    print(response)