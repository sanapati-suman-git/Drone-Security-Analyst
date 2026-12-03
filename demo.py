
from agent.analyst_agent import ask_security_agent
from agent.tools import summarize_video

THREAD_ID = "flytbase-final-demo"


def show_menu():
    print("\n" + "=" * 55)
    print("       DRONE SECURITY ANALYST - LIVE DEMO")
    print("=" * 55)
    print("1. Generate video summary")
    print("2. Investigate restricted-zone security alert")
    print("3. Ask a follow-up question (agent memory)")
    print("4. Ask a custom security question")
    print("5. Exit")
    print("=" * 55)


def main():
    print("Drone Security Analyst")
    print("Using stored video observations and simulated telemetry.")

    while True:
        show_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            result = summarize_video.invoke({
                "source_video": "drone_sample.mp4"
            })
            print("\nVIDEO SUMMARY\n")
            print(result)

        elif choice == "2":
            question = (
                "Investigate the security alert for restricted_test.mp4. "
                "Explain the alert ID, severity, timestamp, detected object, "
                "restricted location, triggering rule, evidence and limitations. "
                "Clearly distinguish the simulated test scenario from a real incident."
            )
            print("\nINVESTIGATION REPORT\n")
            print(ask_security_agent(question, THREAD_ID))

        elif choice == "3":
            question = (
                "What was the alert ID you just investigated? "
                "Why was that alert generated?"
            )
            print("\nFOLLOW-UP / MEMORY TEST\n")
            print(ask_security_agent(question, THREAD_ID))

        elif choice == "4":
            question = input("\nEnter your security question: ").strip()
            if question:
                print("\nAGENT RESPONSE\n")
                print(ask_security_agent(question, THREAD_ID))

        elif choice == "5":
            print("Demo ended.")
            break

        else:
            print("Invalid option. Please select 1 to 5.")


if __name__ == "__main__":
    main()
