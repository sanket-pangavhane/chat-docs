import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path


class RAGLogger:
    """Custom logger for RAG system with daily rotating files"""

    def __init__(self, name: str = "rag_system"):
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        # Clear any existing handlers and setup fresh
        self.logger.handlers.clear()
        self._setup_logger()

    def _setup_logger(self):
        """Setup logger with file and console handlers"""
        # Create logs directory at backend root
        backend_root = Path(__file__).parent.parent.parent
        log_dir = backend_root / "logs"
        log_dir.mkdir(exist_ok=True)

        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # File handler with daily rotation
        log_file = log_dir / f"{self.name}.log"
        file_handler = TimedRotatingFileHandler(
            filename=str(log_file),
            when='midnight',
            interval=1,
            backupCount=30,  # Keep 30 days of logs
            encoding='utf-8'
        )
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        file_handler.suffix = "%Y-%m-%d"
        
        # Force immediate flush to file
        file_handler.flush()

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)

        # Add handlers
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)
        self._flush_handlers()

    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)
        self._flush_handlers()

    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)
        self._flush_handlers()

    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)
        self._flush_handlers()
    
    def _flush_handlers(self):
        """Flush all handlers to ensure immediate write"""
        for handler in self.logger.handlers:
            handler.flush()


# Global logger instance
logger = RAGLogger()


# Convenience functions
def log_info(message: str):
    """Log info message"""
    logger.info(message)


def log_error(message: str):
    """Log error message"""
    logger.error(message)


def log_warning(message: str):
    """Log warning message"""
    logger.warning(message)


def log_debug(message: str):
    """Log debug message"""
    logger.debug(message)
