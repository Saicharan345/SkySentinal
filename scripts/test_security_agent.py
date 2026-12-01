
from src.security_agent import create_security_agent


def main():
    print("Initializing SkySentinel AI Agent...")

    agent = create_security_agent()

    questions = [
        "What objects were detected in the video?",
        "Show me the event detected at 2 seconds."
    ]

    for question in questions:
        print("\nQuestion:", question)

        response = agent.invoke({
            "messages": [
                {"role": "user", "content": question}
            ]
        })

        print("\nSkySentinel:")
        print(response["messages"][-1].content)


if __name__ == "__main__":
    main()
