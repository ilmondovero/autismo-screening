"""
Configurazione pytest e fixtures condivise per tutti i test
"""
import pytest
import os
import sys
import tempfile
import shutil
import pandas as pd
import numpy as np
from pathlib import Path

# Aggiungi il percorso del progetto al PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app as flask_app
from backend.models.data_processor import DataProcessor
from backend.models.model_trainer import ModelTrainer


@pytest.fixture
def app():
    """Fixture per l'applicazione Flask"""
    flask_app.config['TESTING'] = True
    flask_app.config['DEBUG'] = False
    return flask_app


@pytest.fixture
def client(app):
    """Fixture per il client di test Flask"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Fixture per il test runner CLI"""
    return app.test_cli_runner()


@pytest.fixture
def temp_dir():
    """Crea una directory temporanea per i test"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def sample_data():
    """Crea dati di esempio per i test"""
    np.random.seed(42)
    n_samples = 100
    
    data = pd.DataFrame({
        'A1': np.random.randint(0, 2, n_samples),
        'A2': np.random.randint(0, 2, n_samples),
        'A3': np.random.randint(0, 2, n_samples),
        'A4': np.random.randint(0, 2, n_samples),
        'A5': np.random.randint(0, 2, n_samples),
        'A6': np.random.randint(0, 2, n_samples),
        'A7': np.random.randint(0, 2, n_samples),
        'A8': np.random.randint(0, 2, n_samples),
        'A9': np.random.randint(0, 2, n_samples),
        'A10': np.random.randint(0, 2, n_samples),
        'Age_Mons': np.random.randint(12, 48, n_samples),
        'Qchat-10-Score': np.random.randint(0, 11, n_samples),
        'Sex': np.random.choice(['M', 'F'], n_samples),
        'Ethnicity': np.random.choice(['White European', 'Asian', 'Black', 'Hispanic'], n_samples),
        'Jaundice': np.random.choice(['Yes', 'No'], n_samples),
        'Family_mem_with_ASD': np.random.choice(['Yes', 'No'], n_samples),
        'Who_completed_the_test': np.random.choice(['Family Member', 'Health Care Professional'], n_samples),
        'ASD_traits': np.random.choice(['Yes', 'No'], n_samples)
    })
    
    return data


@pytest.fixture
def mock_csv_files(temp_dir, sample_data):
    """Crea file CSV mock per i test"""
    # Dataset 1
    file1 = os.path.join(temp_dir, 'Toddler Autism dataset July 2018.csv')
    sample_data1 = sample_data.copy()
    sample_data1.insert(0, 'Case_No', range(1, len(sample_data1) + 1))
    sample_data1.to_csv(file1, index=False)
    
    # Dataset 2
    file2 = os.path.join(temp_dir, 'data_csv.csv')
    sample_data2 = sample_data.copy()
    # Aggiungi colonne extra per simulare il dataset reale
    for i in range(11, 28):
        sample_data2[f'col_{i}'] = 0
    sample_data2.to_csv(file2, index=False)
    
    # Dataset 3
    file3 = os.path.join(temp_dir, 'autism_screening.csv')
    sample_data3 = sample_data.copy()
    sample_data3['age'] = sample_data3['Age_Mons']
    sample_data3 = sample_data3.drop('Age_Mons', axis=1)
    # Riorganizza le colonne per simulare il dataset reale
    cols = list(sample_data3.columns)
    sample_data3 = sample_data3[cols[:11] + cols[12:] + [cols[11]]]
    sample_data3.to_csv(file3, index=False)
    
    return file1, file2, file3


@pytest.fixture
def data_processor():
    """Fixture per DataProcessor"""
    return DataProcessor()


@pytest.fixture
def model_trainer():
    """Fixture per ModelTrainer"""
    return ModelTrainer()


@pytest.fixture
def trained_models(data_processor, sample_data):
    """Fixture per modelli addestrati"""
    data_processor.processed_data = sample_data
    X, y = data_processor.prepare_features()
    X_train, X_test, y_train, y_test = data_processor.split_data(X, y)
    
    trainer = ModelTrainer()
    trainer.train_all_models(X_train, y_train, X_test, y_test)
    
    return trainer, data_processor


@pytest.fixture
def api_headers():
    """Headers comuni per le richieste API"""
    return {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }


@pytest.fixture
def sample_prediction_request():
    """Richiesta di predizione di esempio"""
    return {
        'A1': 1,
        'A2': 0,
        'A3': 1,
        'A4': 0,
        'A5': 1,
        'A6': 0,
        'A7': 1,
        'A8': 0,
        'A9': 1,
        'A10': 0,
        'Age_Mons': 24,
        'Sex': 'M',
        'Ethnicity': 'White European',
        'Jaundice': 'No',
        'Family_mem_with_ASD': 'No',
        'Who_completed_the_test': 'Family Member'
    }


# Mock per evitare di caricare i file reali durante i test
@pytest.fixture(autouse=True)
def mock_file_paths(monkeypatch, temp_dir, mock_csv_files):
    """Mock automatico dei percorsi dei file"""
    file1, file2, file3 = mock_csv_files
    
    def mock_read_csv(filepath, *args, **kwargs):
        if 'Toddler Autism dataset July 2018.csv' in filepath:
            return pd.read_csv(file1)
        elif 'data_csv.csv' in filepath:
            return pd.read_csv(file2)
        elif 'autism_screening.csv' in filepath:
            return pd.read_csv(file3)
        else:
            return pd.read_csv(filepath, *args, **kwargs)
    
    monkeypatch.setattr(pd, 'read_csv', mock_read_csv)