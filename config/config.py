import os


class Config:
    """Configurazione dell'applicazione"""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'

    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    DATA_DIR = os.environ.get('DATA_DIR', BASE_DIR)

    # Model training parameters
    TEST_SIZE = 0.2
    RANDOM_STATE = 69

    # Neural network parameters
    NN_EPOCHS = 100
    NN_BATCH_SIZE = 20
    NN_VALIDATION_SPLIT = 0.2
