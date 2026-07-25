"""Conversation memory module for follow-up questions."""

from dataclasses import dataclass, field
from typing import List
from datetime import datetime


@dataclass
class Message:
    """A single message in the conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Conversation:
    """Stores the conversation history for a research session."""
    messages: List[Message] = field(default_factory=list)
    topic: str = ""
    
    def add_user_message(self, content: str):
        """Add a user message to the conversation."""
        self.messages.append(Message(role="user", content=content))
    
    def add_assistant_message(self, content: str):
        """Add an assistant message to the conversation."""
        self.messages.append(Message(role="assistant", content=content))
    
    def get_context(self, max_messages: int = 10) -> str:
        """Get formatted conversation context for the AI.
        
        Args:
            max_messages: Maximum number of recent messages to include.
            
        Returns:
            Formatted conversation context string.
        """
        recent_messages = self.messages[-max_messages:]
        
        context = f"Original Research Topic: {self.topic}\n\n"
        context += "Conversation History:\n"
        
        for msg in recent_messages:
            role_label = "User" if msg.role == "user" else "Assistant"
            context += f"{role_label}: {msg.content}\n"
        
        return context
    
    def clear(self):
        """Clear the conversation history."""
        self.messages.clear()
