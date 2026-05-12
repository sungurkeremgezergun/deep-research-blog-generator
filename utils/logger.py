"""
Logger
Simple logging utility for the application
"""

import sys
from datetime import datetime
from typing import Optional


class Logger:
    """Simple logger for application events"""
    
    # ANSI color codes
    COLORS = {
        'reset': '\033[0m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
    }
    
    # Emoji indicators
    ICONS = {
        'info': 'ℹ️ ',
        'success': '✅',
        'warning': '⚠️ ',
        'error': '❌',
        'search': '🔍',
        'generate': '✍️ ',
        'save': '💾',
        'rocket': '🚀',
        'brain': '🧠',
        'chart': '📊',
    }
    
    def __init__(self, verbose: bool = True):
        """
        Initialize logger
        
        Args:
            verbose: Enable verbose logging
        """
        self.verbose = verbose
    
    def _format_message(self, level: str, message: str, color: Optional[str] = None) -> str:
        """
        Format log message
        
        Args:
            level: Log level (info, success, warning, error)
            message: Message to log
            color: Optional color name
            
        Returns:
            Formatted message
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        icon = self.ICONS.get(level, '')
        
        if color and color in self.COLORS:
            return f"{self.COLORS[color]}{icon} [{timestamp}] {message}{self.COLORS['reset']}"
        
        return f"{icon} [{timestamp}] {message}"
    
    def info(self, message: str):
        """Log info message"""
        if self.verbose:
            print(self._format_message('info', message, 'cyan'))
    
    def success(self, message: str):
        """Log success message"""
        print(self._format_message('success', message, 'green'))
    
    def warning(self, message: str):
        """Log warning message"""
        print(self._format_message('warning', message, 'yellow'))
    
    def error(self, message: str):
        """Log error message"""
        print(self._format_message('error', message, 'red'), file=sys.stderr)
    
    def section(self, title: str):
        """Log section header"""
        print(f"\n{'='*60}")
        print(f"{self.ICONS['rocket']} {title}")
        print(f"{'='*60}\n")
    
    def subsection(self, title: str):
        """Log subsection header"""
        print(f"\n{self.ICONS['brain']} {title}")
        print(f"{'-'*40}")
    
    def step(self, step_num: int, total_steps: int, description: str):
        """Log step in process"""
        print(f"\n{self.ICONS['chart']} Step {step_num}/{total_steps}: {description}")
    
    def progress(self, current: int, total: int, message: str = ""):
        """Log progress"""
        percentage = (current / total) * 100 if total > 0 else 0
        bar_length = 30
        filled = int(bar_length * current / total) if total > 0 else 0
        bar = '█' * filled + '░' * (bar_length - filled)
        
        print(f"\r{self.ICONS['chart']} Progress: [{bar}] {percentage:.1f}% {message}", end='', flush=True)
        
        if current >= total:
            print()  # New line when complete
    
    def divider(self):
        """Print divider line"""
        print(f"\n{'-'*60}\n")

