from src.search import RAGSearch
from src.memory import ChatMemory # Import your memory class

def main():
    rag_search = RAGSearch()
    memory = ChatMemory() # Initialize SQLite memory
    session_id = "default_user" # In production, this would be a unique user ID
    
    print("\n---------------------------------------------------------")
    print("RAG System Ready! (Type 'exit', 'quit', or 'q' to stop)")
    print("---------------------------------------------------------")

    while True:
        query = input("\nEnter your Question: ").strip()
        
        if query.lower() in ["exit", "quit", "q"]:
            print("Exiting RAG system. Goodbye!")
            break
            
        if not query:
            continue

        # 1. NEW: Fetch history from the DATABASE instead of a list
        chat_history = memory.get_history(session_id, limit=20)

        # 2. Pass history to the search function
        summary = rag_search.search_and_summarize(query, history=chat_history, top_k=3)
        
        print(f"\n>> Answer:\n{summary}")

        # 3. NEW: Save the new exchange to the DATABASE
        memory.add_message(session_id, "User", query)
        memory.add_message(session_id, "Assistant", summary)

if __name__ == "__main__":
    main()