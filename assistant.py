# assistant.py
import sys, os
sys.path.append(os.path.dirname(__file__))

from personas.Huda import HUDA_PROMPT, HUDA_NAME
from personas.Hadi import HADI_PROMPT, HADI_NAME
from assistant_core import ChatBot
from persona_selector import select_persona
from rag_store import RAGRetriever

# Initialize chatbots per persona
chatbots = {
    "huda": ChatBot(template=HUDA_PROMPT, name=HUDA_NAME),
    "hadi": ChatBot(template=HADI_PROMPT, name=HADI_NAME)
}

# Initialize RAG retriever for Hadi
retriever = RAGRetriever(docs_path="docs")

print("Welcome to Car Assistant! Ask a question (type 'exit' to quit).")

while True:
    user_input = input("You: ")
    if user_input.lower() == "exit":
        break

    # Decide persona automatically
    persona_key = select_persona(user_input)
    chatbot = chatbots[persona_key]

    # Use RAG only for Hadi (technical questions)
    if persona_key == "hadi":
        response = chatbot.respond_with_rag(user_input, retriever=retriever)
    else:
        response = chatbot.respond(user_input)

    print(f"{chatbot.name}: {response}")
