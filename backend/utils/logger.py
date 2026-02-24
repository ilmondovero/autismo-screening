import logging
import os
from datetime import datetime

def setup_logger(name: str = 'autismo_app', log_dir: str = 'logs') -> logging.Logger:
    """Configura il sistema di logging"""
    
    # Crea la directory dei log se non esiste
    os.makedirs(log_dir, exist_ok=True)
    
    # Configura il logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # File handler
    log_file = os.path.join(log_dir, f'autismo_{datetime.now().strftime("%Y%m%d")}.log')
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Aggiungi gli handler
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger