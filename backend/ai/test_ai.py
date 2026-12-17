
from backend.ai.ollama_client import parth_ai


print("\nParth AI Brain Test")
print("-------------------")

while True:

    question = input("\nYou: ").strip()

    if question.lower() in ["quit", "exit", "bye"]:
        print("Parth: Goodbye!")
        break

    answer = parth_ai.chat(question)

    print("\nParth:", answer)
