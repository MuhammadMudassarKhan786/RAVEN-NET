"""
Logging Module - RAVEN-NET System Logger
"""

import time
import json
import os
from typing import Any, Optional, Dict, List
from datetime import datetime


class Logger:
    """
    Comprehensive logging system with multiple outputs
    """
    
    # Define log levels as class attributes
    DEBUG = 0
    INFO = 1
    WARNING = 2
    ERROR = 3
    CRITICAL = 4
    
    def __init__(self, level: int = INFO, log_file: str = None):
        self.level = level
        self.logs = []
        self.current_log = []
        self.log_file = log_file
        
        # Color codes for terminal output
        self.colors = {
            'DEBUG': '\033[94m',      # Blue
            'INFO': '\033[92m',       # Green
            'WARNING': '\033[93m',    # Yellow
            'ERROR': '\033[91m',      # Red
            'CRITICAL': '\033[95m',   # Magenta
            'RESET': '\033[0m'        # Reset
        }
        
        # Module-specific logging
        self.module_logs = {}
        self.module_levels = {}
        
        # Log rotation
        self.max_log_size = 10000
        self.log_count = 0
        
        # Windows doesn't support ANSI colors, disable if on Windows
        import platform
        if platform.system() == 'Windows':
            self.colors = {k: '' for k in self.colors}
            self.colors['RESET'] = ''
        
    def set_level(self, level: int):
        """Set global log level"""
        self.level = level
        
    def set_module_level(self, module: str, level: int):
        """Set log level for specific module"""
        self.module_levels[module] = level
        
    def debug(self, message: str, data: Any = None, module: str = None):
        if self._should_log(self.DEBUG, module):
            self._log('DEBUG', message, data, module)
            
    def info(self, message: str, data: Any = None, module: str = None):
        if self._should_log(self.INFO, module):
            self._log('INFO', message, data, module)
            
    def warning(self, message: str, data: Any = None, module: str = None):
        if self._should_log(self.WARNING, module):
            self._log('WARNING', message, data, module)
            
    def error(self, message: str, data: Any = None, module: str = None):
        if self._should_log(self.ERROR, module):
            self._log('ERROR', message, data, module)
            
    def critical(self, message: str, data: Any = None, module: str = None):
        if self._should_log(self.CRITICAL, module):
            self._log('CRITICAL', message, data, module)
            
    def _should_log(self, level: int, module: str = None) -> bool:
        """Check if log should be recorded"""
        if module and module in self.module_levels:
            return level >= self.module_levels[module]
        return level >= self.level
        
    def _log(self, level: str, message: str, data: Any = None, module: str = None):
        """Internal logging method"""
        log_entry = {
            'timestamp': time.time(),
            'datetime': datetime.now().isoformat(),
            'level': level,
            'message': message,
            'data': data,
            'module': module or 'main'
        }
        
        self.logs.append(log_entry)
        self.current_log.append(log_entry)
        self.log_count += 1
        
        # Print to console with colors
        self._print_to_console(log_entry)
        
        # Write to file if configured
        if self.log_file:
            self._write_to_file(log_entry)
            
        # Rotate logs if needed
        if self.log_count > self.max_log_size:
            self._rotate_logs()
            
    def _print_to_console(self, log_entry: Dict):
        """Print log to console with colors"""
        timestamp = time.strftime('%H:%M:%S', time.localtime(log_entry['timestamp']))
        level = log_entry['level']
        color = self.colors.get(level, '')
        reset = self.colors['RESET']
        
        module_str = f"[{log_entry['module']}]" if log_entry['module'] else ""
        
        # Simple print without colors (for Windows compatibility)
        if not color:
            print(f"[{timestamp}] [{level}] {module_str} {log_entry['message']}")
        else:
            print(f"{color}[{timestamp}] [{level}] {module_str} {log_entry['message']}{reset}")
        
        if log_entry['data']:
            print(f"  Data: {log_entry['data']}")
            
    def _write_to_file(self, log_entry: Dict):
        """Write log to file"""
        try:
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception as e:
            print(f"Error writing log to file: {e}")
            
    def _rotate_logs(self):
        """Rotate logs when max size reached"""
        self.logs = self.logs[-self.max_log_size//2:]
        self.log_count = len(self.logs)
        
        # Rotate file if exists
        if self.log_file and os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r') as f:
                    lines = f.readlines()
                with open(self.log_file, 'w') as f:
                    f.writelines(lines[-self.max_log_size//2:])
            except Exception:
                pass
                
    def clear(self):
        """Clear current log"""
        self.current_log = []
        
    def get_logs(self, level: str = None, module: str = None, count: int = None) -> List[Dict]:
        """Get logs with filters"""
        logs = self.logs
        
        if level:
            logs = [l for l in logs if l['level'] == level]
            
        if module:
            logs = [l for l in logs if l['module'] == module]
            
        if count:
            logs = logs[-count:]
            
        return logs
        
    def get_recent(self, count: int = 100) -> List[Dict]:
        """Get recent logs"""
        return self.current_log[-count:] if self.current_log else []
        
    def get_errors(self) -> List[Dict]:
        """Get all error and critical logs"""
        return [l for l in self.logs if l['level'] in ['ERROR', 'CRITICAL']]
        
    def get_warnings(self) -> List[Dict]:
        """Get all warning logs"""
        return [l for l in self.logs if l['level'] == 'WARNING']
        
    def filter_by_message(self, keyword: str) -> List[Dict]:
        """Filter logs by keyword in message"""
        return [l for l in self.logs if keyword.lower() in l['message'].lower()]
        
    def export(self, filename: str, include_all: bool = False):
        """Export logs to JSON file"""
        data = {
            'total_logs': len(self.logs),
            'export_time': datetime.now().isoformat(),
            'logs': self.logs if include_all else self.current_log
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
            
    def get_stats(self) -> Dict:
        """Get logging statistics"""
        log_levels = {}
        for log in self.logs:
            level = log['level']
            log_levels[level] = log_levels.get(level, 0) + 1
            
        modules = {}
        for log in self.logs:
            module = log.get('module', 'unknown')
            modules[module] = modules.get(module, 0) + 1
            
        return {
            'total_logs': len(self.logs),
            'by_level': log_levels,
            'by_module': modules,
            'log_count': self.log_count,
            'file': self.log_file
        }
        
    def print_stats(self):
        """Print log statistics"""
        stats = self.get_stats()
        print("\n" + "="*50)
        print("LOGGING STATISTICS")
        print("="*50)
        print(f"Total Logs: {stats['total_logs']}")
        print("\nBy Level:")
        for level, count in stats['by_level'].items():
            print(f"  {level}: {count}")
        print("\nBy Module:")
        for module, count in stats['by_module'].items():
            print(f"  {module}: {count}")
        print("="*50)