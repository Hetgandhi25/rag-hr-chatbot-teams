from botbuilder.core import ActivityHandler, TurnContext
from src.search import RAGSearch
from src.memory import ChatMemory 
import asyncio 
from datetime import datetime, timedelta

class MyRagBot(ActivityHandler):
    def __init__(self):
        print("[INFO] Loading RAG System inside Bot...")
        self.rag = RAGSearch()
        self.memory = ChatMemory() 
        self.SESSION_TIMEOUT_MINUTES = 30
        print("[INFO] RAG System & Memory loaded successfully!")

    async def on_message_activity(self, turn_context: TurnContext):
        user_text = turn_context.activity.text
        session_id = turn_context.activity.conversation.id 

        # --- SESSION MANAGEMENT ---
        if user_text.strip().lower() in ["reset", "restart", "clear"]:
            self.memory.clear_history(session_id)
            await turn_context.send_activity("Session cleared! I have forgotten our previous chat. You can start fresh.")
            return

        last_time = self.memory.get_last_interaction_time(session_id)
        if last_time:
            time_diff = datetime.now() - last_time
            minutes_passed = time_diff.total_seconds() / 60
            if minutes_passed > self.SESSION_TIMEOUT_MINUTES:
                self.memory.clear_history(session_id)
                await turn_context.send_activity(
                    f"Welcome back! It's been over {self.SESSION_TIMEOUT_MINUTES} mins, so I've started a new session."
                )
        
        # Retrieve enough history (20 messages = ~10 exchanges) for production depth
        history = self.memory.get_history(session_id, limit=20)

        async def run_rag():
            return self.rag.search_and_summarize(user_text, history=history)
        
        try:
            rag_task = asyncio.create_task(run_rag())
            try:
                answer = await asyncio.wait_for(rag_task, timeout=2)
            except asyncio.TimeoutError:
                await turn_context.send_activity("Thinking...")
                answer = await rag_task
        except Exception as e:
            answer = f"Sorry, I encountered an error searching the database: {str(e)}"
    
        self.memory.add_message(session_id, "User", user_text)
        self.memory.add_message(session_id, "Assistant", answer)

        await turn_context.send_activity(answer)

    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Hello! I am your RAG Assistant. Ask me anything about the HR documents."
                )