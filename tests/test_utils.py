"""
Test per i moduli utilities
"""
import pytest
import os
import tempfile
import logging
from unittest.mock import patch, Mock

from backend.utils.logger import setup_logger


class TestLogger:
    """Test suite per il sistema di logging"""
    
    def test_setup_logger_default(self):
        """Test setup logger con parametri default"""
        logger = setup_logger()
        
        assert logger.name == 'autismo_app'
        assert logger.level == logging.INFO
        assert len(logger.handlers) == 2  # File e console handler
    
    def test_setup_logger_custom_name(self):
        """Test setup logger con nome personalizzato"""
        custom_name = 'test_logger'
        logger = setup_logger(name=custom_name)
        
        assert logger.name == custom_name
    
    def test_setup_logger_custom_directory(self):
        """Test setup logger con directory personalizzata"""
        with tempfile.TemporaryDirectory() as temp_dir:
            logger = setup_logger(log_dir=temp_dir)
            
            # Verifica che la directory sia stata creata
            assert os.path.exists(temp_dir)
            
            # Simula un log per verificare che il file venga creato
            logger.info("Test message")
            
            # Verifica che il file di log sia stato creato
            log_files = [f for f in os.listdir(temp_dir) if f.endswith('.log')]
            assert len(log_files) > 0
    
    def test_logger_handlers_configuration(self):
        """Test configurazione degli handler"""
        logger = setup_logger()
        
        # Verifica che ci siano due handler (file e console)
        assert len(logger.handlers) == 2
        
        # Verifica i tipi di handler
        handler_types = [type(handler).__name__ for handler in logger.handlers]
        assert 'FileHandler' in handler_types
        assert 'StreamHandler' in handler_types
    
    def test_logger_formatting(self):
        """Test formattazione dei messaggi di log"""
        with tempfile.TemporaryDirectory() as temp_dir:
            logger = setup_logger(log_dir=temp_dir)
            
            # Log un messaggio
            test_message = "Test log message"
            logger.info(test_message)
            
            # Leggi il file di log
            log_files = [f for f in os.listdir(temp_dir) if f.endswith('.log')]
            assert len(log_files) == 1
            
            log_file_path = os.path.join(temp_dir, log_files[0])
            with open(log_file_path, 'r') as f:
                log_content = f.read()
            
            # Verifica che il messaggio sia nel formato corretto
            assert test_message in log_content
            assert 'INFO' in log_content
            assert 'autismo_app' in log_content
    
    def test_logger_levels(self):
        """Test diversi livelli di logging"""
        with tempfile.TemporaryDirectory() as temp_dir:
            logger = setup_logger(log_dir=temp_dir)
            
            # Test diversi livelli
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
            
            # Leggi il file di log
            log_files = [f for f in os.listdir(temp_dir) if f.endswith('.log')]
            log_file_path = os.path.join(temp_dir, log_files[0])
            
            with open(log_file_path, 'r') as f:
                log_content = f.read()
            
            # Debug non dovrebbe essere presente (livello INFO)
            assert "Debug message" not in log_content
            # Gli altri dovrebbero essere presenti
            assert "Info message" in log_content
            assert "Warning message" in log_content
            assert "Error message" in log_content
            assert "Critical message" in log_content
    
    def test_multiple_loggers(self):
        """Test creazione di logger multipli"""
        logger1 = setup_logger('logger1')
        logger2 = setup_logger('logger2')
        
        assert logger1.name != logger2.name
        assert logger1 is not logger2
    
    @patch('os.makedirs')
    def test_log_directory_creation_error(self, mock_makedirs):
        """Test gestione errori nella creazione directory"""
        mock_makedirs.side_effect = PermissionError("Permission denied")
        
        # Il test non dovrebbe fallire anche se la directory non può essere creata
        # perché la funzione gestisce l'errore
        with pytest.raises(PermissionError):
            setup_logger(log_dir='/invalid/path')
    
    def test_logger_singleton_behavior(self):
        """Test comportamento singleton del logger"""
        logger1 = setup_logger('same_name')
        logger2 = setup_logger('same_name')
        
        # Python logging usa nomi unici, quindi dovrebbero essere lo stesso oggetto
        assert logger1.name == logger2.name
        # Ma potrebbero avere handler duplicati se chiamato più volte


class TestConfigUtils:
    """Test per utilities di configurazione"""
    
    def test_environment_variable_handling(self):
        """Test gestione variabili d'ambiente"""
        # Test che le variabili d'ambiente vengano lette correttamente
        with patch.dict(os.environ, {'TEST_VAR': 'test_value'}):
            value = os.environ.get('TEST_VAR', 'default')
            assert value == 'test_value'
        
        # Test valore default
        value = os.environ.get('NON_EXISTENT_VAR', 'default')
        assert value == 'default'


class TestDataValidation:
    """Test per utilities di validazione dati"""
    
    def test_validate_age_range(self):
        """Test validazione range età"""
        def validate_age(age_months):
            return 12 <= age_months <= 48
        
        assert validate_age(24) is True
        assert validate_age(12) is True
        assert validate_age(48) is True
        assert validate_age(11) is False
        assert validate_age(49) is False
    
    def test_validate_qchat_score(self):
        """Test validazione punteggio Q-Chat"""
        def validate_qchat_score(score):
            return 0 <= score <= 10
        
        assert validate_qchat_score(5) is True
        assert validate_qchat_score(0) is True
        assert validate_qchat_score(10) is True
        assert validate_qchat_score(-1) is False
        assert validate_qchat_score(11) is False
    
    def test_validate_binary_fields(self):
        """Test validazione campi binari"""
        valid_values = ['Yes', 'No']
        
        def validate_binary(value):
            return value in valid_values
        
        assert validate_binary('Yes') is True
        assert validate_binary('No') is True
        assert validate_binary('yes') is False
        assert validate_binary('Maybe') is False
    
    def test_validate_gender(self):
        """Test validazione genere"""
        valid_genders = ['M', 'F']
        
        def validate_gender(gender):
            return gender in valid_genders
        
        assert validate_gender('M') is True
        assert validate_gender('F') is True
        assert validate_gender('m') is False
        assert validate_gender('Male') is False
    
    def test_validate_ethnicity(self):
        """Test validazione etnia"""
        valid_ethnicities = [
            'White European', 'Asian', 'Black', 'Hispanic', 
            'Middle Eastern', 'South Asian', 'Native Indian', 
            'Mixed', 'Latino', 'Pacifica', 'Others'
        ]
        
        def validate_ethnicity(ethnicity):
            return ethnicity in valid_ethnicities
        
        assert validate_ethnicity('White European') is True
        assert validate_ethnicity('Asian') is True
        assert validate_ethnicity('Invalid') is False


class TestErrorHandling:
    """Test per gestione errori"""
    
    def test_safe_division(self):
        """Test divisione sicura"""
        def safe_divide(a, b):
            try:
                return a / b
            except ZeroDivisionError:
                return 0
        
        assert safe_divide(10, 2) == 5
        assert safe_divide(10, 0) == 0
    
    def test_safe_json_parsing(self):
        """Test parsing JSON sicuro"""
        import json
        
        def safe_json_parse(json_string):
            try:
                return json.loads(json_string)
            except json.JSONDecodeError:
                return None
        
        assert safe_json_parse('{"key": "value"}') == {"key": "value"}
        assert safe_json_parse('invalid json') is None
    
    def test_safe_file_operations(self):
        """Test operazioni file sicure"""
        def safe_read_file(filepath):
            try:
                with open(filepath, 'r') as f:
                    return f.read()
            except FileNotFoundError:
                return None
            except PermissionError:
                return None
        
        # Test con file inesistente
        assert safe_read_file('/non/existent/file') is None