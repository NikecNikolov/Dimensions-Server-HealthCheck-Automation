"""Logger class for capturing terminal output to file."""

import sys


class Logger:
    """Redirects stdout/stderr to both console and log file."""
    
    def __init__(self, log_file_path):
        """Initialize logger with output file path.
        
        Args:
            log_file_path: Path to the log file
        """
        self.terminal = sys.stdout
        self.log_file = open(log_file_path, 'w', encoding='utf-8')

    def write(self, message):
        """Write message to both terminal and log file.
        
        Args:
            message: Text to write
        """
        self.terminal.write(message)
        self.log_file.write(message)
        self.log_file.flush()

    def flush(self):
        """Flush both terminal and log file buffers."""
        self.terminal.flush()
        self.log_file.flush()

    def close(self):
        """Close the log file."""
        self.log_file.close()
