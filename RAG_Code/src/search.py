import os
from dotenv import load_dotenv
from src.vectorstore import FaissVectorStore
from langchain_community.chat_models import ChatOllama

load_dotenv()

class RAGSearch:



    # UPDATED: Default model set to 'llama3.1' (8B) as per your previous config



    def __init__(self, persist_dir: str = "faiss_store", embedding_model: str = "all-MiniLM-L6-v2", llm_model: str = "mistral"):



        self.vectorstore = FaissVectorStore(persist_dir, embedding_model)



        # --- Caching Logic (Requirement 2) ---



        faiss_path = os.path.join(persist_dir, "faiss.index")



        meta_path = os.path.join(persist_dir, "metadata.pkl")



        # Only build if the vector store does NOT exist



        if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):



            print(f"[INFO] Vector store not found in '{persist_dir}'. Building index...")



            from src.data_loader import load_all_documents



            docs = load_all_documents("data")



            self.vectorstore.build_from_documents(docs)



        else:



            print(f"[INFO] Found existing vector store in '{persist_dir}'. Loading...")



            self.vectorstore.load()



 

        # UPDATED: Initialize Ollama instead of Groq



        print(f"[INFO] Connecting to Local Ollama Model: {llm_model}...")



        self.llm = ChatOllama(



            model=llm_model,



            base_url="http://127.0.0.1:11434", # Standard Ollama URL



            temperature=0.1 # Low temperature for factual RAG responses



        )



        print(f"[INFO] Ollama initialized successfully: {llm_model}")

 

# UPDATED: Added 'history' parameter to the function signature

    def search_and_summarize(self, query: str, history: list = [], top_k: int = 5) -> str:



        # --- FIX 1: Python-side Greeting Handler (Crucial for "Hello") ---

        clean_query = query.lower().strip().replace("!", "")

        greetings = ["hi", "hello", "hii", "hiii", "hey", "good morning", "how are you"]

        

        if clean_query in greetings or (len(clean_query) < 5 and clean_query.startswith("hi")):

            return "Hello! I am your HR Policy Assistant. How can I help you today?"



        # --- NEW: Query Contextualization (Requirement: Understand "it", "that", "this") ---

        # If there is history, we ask the LLM to clarify the query before searching FAISS.

        search_query = query

        if history:

            # We use a very short, specific prompt to rewrite the query

            context_prompt = f"""

            Given the conversation history, rewrite the follow-up question to be a standalone search query.

            History: {history[-2:]}

            Follow-up: {query}

            Standalone Question:"""

            

            # Use Ollama to get the clarified query (e.g., "Example of sandwich leave")

            context_response = self.llm.invoke(context_prompt)

            search_query = context_response.content.strip()



        # --- Standard RAG Search (Using the contextualized search_query) ---

        results = self.vectorstore.query(search_query, top_k=top_k)

        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]

        context = "\n\n".join(texts)



        # --- UPDATED: Format History String ---

        history_str = ""

        if history:

            # Formats history for the final answer generation

            history_str = "PREVIOUS CONVERSATION:\n" + "\n".join([f"{role}: {msg}" for role, msg in history]) + "\n\n"



        # --- UPDATED PROMPT: More explicit instructions for follow-up questions ---

        prompt = f"""You are a helpful HR Assistant.

 

{history_str}



Follow these rules strictly:

 

1. GREETINGS: If the user says "Hi", "Hello", or asks "How are you", reply politely and ask how you can help with HR queries.

2. KNOWLEDGE: Answer ONLY the specific question asked. Use the Context below and the PREVIOUS CONVERSATION above to understand what the user is referring to.

3. UNKNOWN: If the answer is not in the Context and it is not a greeting, say "I don't have relevant information about that in the provided context".

4. NO EXTRA NOTES: Never append extra caveats like "it's important to note that", "Additionally", or provide extra policy info. Stop generating text the exact moment the specific question is answered.

Context:

{context}

 

Question: {query}

 

Answer:"""



        # Ollama invoke accepts the string prompt directly

        response = self.llm.invoke(prompt)

        return response.content

