# assistant_core.py
from langchain_ollama import OllamaLLM

from langchain_core.prompts import ChatPromptTemplate

class ChatBot:
    """
    Core chatbot class: handles LLM setup, prompt formatting, and conversation memory.
    Supports RAG with source citations.
    """
    def __init__(self, template: str, name: str, model_name="llama3.2:3b", temperature=0.5):
        self.name = name
        self.template = template
        self.model = OllamaLLM(model=model_name, temperature=temperature)
        self.prompt = ChatPromptTemplate.from_template(template)
        self.chain = self.prompt | self.model
        self.context = ""

    def add_to_context(self, user_input: str, bot_response: str):
        self.context += f"\nUser: {user_input}\n{self.name}: {bot_response}"

    def single_turn(self, user_input: str) -> str:
        """
        Generate response for a single user input without updating internal context.
        """
        response = self.chain.invoke({"context": self.context, "question": user_input})
        return response

    def respond(self, user_input: str) -> str:
        """
        Generate response and update context memory.
        """
        response = self.single_turn(user_input)
        self.add_to_context(user_input, response)
        return response

    def respond_with_rag(self, user_input: str, retriever=None, k=3) -> str:
        """
        Respond to user input using retrieved documents, including source citations.
        """
        context_text = self.context
        retrieved_docs = ""

        if retriever:
            docs = retriever.retrieve(user_input, k=k)
            # Include filename/source if available in metadata
            retrieved_docs = "\n".join([
                f"[{d.metadata.get('source', 'unknown')}] {d.page_content}" for d in docs
            ])
            context_text += f"\n\nReference docs:\n{retrieved_docs}"

        response = self.chain.invoke({"context": context_text, "question": user_input})
        self.add_to_context(user_input, response)
        return response
