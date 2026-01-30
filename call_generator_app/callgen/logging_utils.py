"""Thread-safe logging utilities."""

import queue
from datetime import datetime
from typing import Optional


class LogQueue:
    """Thread-safe log message queue."""
    
    def __init__(self, maxsize: int = 1000):
        self.queue = queue.Queue(maxsize=maxsize)
    
    def log(self, message: str, level: str = "INFO"):
        """Add a log message to the queue."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted = f"[{timestamp}] [{level}] {message}"
        try:
            self.queue.put_nowait(formatted)
        except queue.Full:
            # If queue is full, drop oldest message
            try:
                self.queue.get_nowait()
                self.queue.put_nowait(formatted)
            except:
                pass
    
    def info(self, message: str):
        """Log info message."""
        self.log(message, "INFO")
    
    def warning(self, message: str):
        """Log warning message."""
        self.log(message, "WARNING")
    
    def error(self, message: str):
        """Log error message."""
        self.log(message, "ERROR")
    
    def get_all(self) -> list[str]:
        """Get all pending log messages."""
        messages = []
        while True:
            try:
                messages.append(self.queue.get_nowait())
            except queue.Empty:
                break
        return messages

