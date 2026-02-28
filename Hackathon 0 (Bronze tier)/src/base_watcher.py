#!/usr/bin/env python3
"""
Base Watcher Class - Abstract base class for all watchers

This class defines the interface that all watcher implementations must follow.
It provides common functionality and ensures consistency across different watcher types.

Usage:
    from base_watcher import BaseWatcher
    
    class MyWatcher(BaseWatcher):
        def check_for_updates(self) -> list:
            # Return list of new items to process
            return []
        
        def create_action_file(self, item) -> Path:
            # Create .md file in Needs_Action folder
            return Path()
"""

import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
import os

class BaseWatcher(ABC):
    """
    Abstract base class for all watchers.
    
    All watchers must implement:
    - check_for_updates(): Return list of new items to process
    - create_action_file(item): Create .md file in Needs_Action folder
    """
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the base watcher.
        
        Args:
            vault_path (str): Path to the Obsidian vault
            check_interval (int): How often to check for updates (seconds)
        """
        self.vault_path = Path(vault_path).resolve()
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        
        # Ensure needs_action directory exists
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)
        
        # Add console handler if none exists
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
    
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items that need processing.
        
        Returns:
            list: List of new items to process
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a markdown file in the Needs_Action folder for a given item.
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path: Path to the created action file
        """
        pass
    
    def run(self):
        """
        Run the watcher in a continuous loop.
        
        This method should be called to start the watcher.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        self.create_action_file(item)
                except Exception as e:
                    self.logger.error(f'Error in {self.__class__.__name__}: {e}')
                
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Unexpected error in {self.__class__.__name__}: {e}')
            raise

# Helper function to get current timestamp
def get_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return time.strftime('%Y-%m-%dT%H:%M:%S')

# Helper function to create standardized metadata
def create_metadata_yaml(**kwargs) -> str:
    """
    Create YAML metadata header for action files.
    
    Args:
        **kwargs: Key-value pairs for metadata
        
    Returns:
        str: YAML metadata string
    """
    lines = ['---']
    for key, value in kwargs.items():
        if isinstance(value, str) and '\n' in value:
            lines.append(f'{key}: |')
            for line in value.split('\n'):
                lines.append(f'  {line}')
        else:
            lines.append(f'{key}: {value}')
    lines.append('---')
    return '\n'.join(lines)

# Example usage (for testing)
if __name__ == "__main__":
    # This is just for demonstration - actual watchers will inherit from BaseWatcher
    print("BaseWatcher class loaded successfully")
    print("All watchers must implement check_for_updates() and create_action_file()")