"""Base sink interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any


class Sink(ABC):
    """Abstract base class for output sinks."""
    
    @abstractmethod
    def open(self):
        """Open/initialize the sink."""
        pass
    
    @abstractmethod
    def write_batch(self, records: List[Dict[str, Any]]):
        """Write a batch of records.
        
        Args:
            records: List of call record dictionaries
        """
        pass
    
    @abstractmethod
    def close(self):
        """Close/cleanup the sink."""
        pass

