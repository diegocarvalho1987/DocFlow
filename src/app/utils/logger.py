"""
Logging configuration for DocFlow
Provides daily rotating log files with formatted output
SECURITY: Logs are sanitized to remove sensitive data
"""
import logging
import os
import datetime
import platform
from logging.handlers import TimedRotatingFileHandler
from .log_sanitizer import LogSanitizer

LOGGER_NAME = "docflow"

# Path for daily logs: logs/execution_YYYY-MM-DD.log
LOG_DIR = os.path.join(os.path.expanduser('~'), '.docflow', 'logs')
os.makedirs(LOG_DIR, exist_ok=True)


def _get_today_logfile():
    """Get today's log file path"""
    date = datetime.datetime.now().strftime('%Y-%m-%d')
    return os.path.join(LOG_DIR, f'execution_{date}.log')


class DayLogFormatter(logging.Formatter):
    """Custom formatter for daily log files with sanitization"""
    
    def format(self, record):
        """Format log record with timestamp, level, module, and message (sanitized)"""
        dt = datetime.datetime.fromtimestamp(record.created).strftime('%Y-%m-%d %H:%M:%S')
        record.message = record.getMessage()
        # Sanitize sensitive data from log message
        sanitized_message = LogSanitizer.sanitize(record.message)
        line = f"{dt} | {record.levelname:7} | {record.module} | {sanitized_message}"
        return line


def get_logger(module_name=None):
    """
    Get or create a logger instance
    
    Args:
        module_name: Optional module name for the logger
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(module_name or LOGGER_NAME)
    if logger.hasHandlers():  # Singleton to avoid duplicate handlers
        return logger

    logger.setLevel(logging.INFO)

    # File handler for daily logs
    log_file = _get_today_logfile()
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setFormatter(DayLogFormatter())
    logger.addHandler(file_handler)
    
    # Set secure file permissions (owner read/write only)
    if platform.system() != 'Windows':
        try:
            os.chmod(log_file, 0o600)
        except Exception:
            pass  # Ignore if file doesn't exist yet or permission error

    # Stream handler for console
    stream_handler = logging.StreamHandler()
    stream_handler.setFormatter(DayLogFormatter())
    logger.addHandler(stream_handler)

    logger.propagate = False
    
    # Header for new execution
    logger.info("\n\n========== START %s ==========" % datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    return logger

