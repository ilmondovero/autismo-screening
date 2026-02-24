"""
Test per il modulo data_processor.py
"""
import pytest
import pandas as pd
import numpy as np
import os
from unittest.mock import Mock, patch, MagicMock

from backend.models.data_processor import DataProcessor


class TestDataProcessor:
    """Test suite per la classe DataProcessor"""
    
    def test_init(self):
        """Test inizializzazione DataProcessor"""
        processor = DataProcessor()
        
        assert processor.scaler is not None
        assert isinstance(processor.label_encoders, dict)
        assert processor.feature_columns is None
        assert processor.processed_data is None
    
    def test_load_datasets(self, data_processor, mock_csv_files):
        """Test caricamento e unione dei dataset"""
        data = data_processor.load_datasets()
        
        assert isinstance(data, pd.DataFrame)
        assert len(data) > 0
        assert 'ASD_traits' in data.columns
        assert 'Age_Mons' in data.columns
        assert data_processor.processed_data is not None
    
    def test_load_datasets_error_handling(self, data_processor, monkeypatch):
        """Test gestione errori nel caricamento dataset"""
        def mock_read_csv(*args, **kwargs):
            raise FileNotFoundError("File not found")
        
        monkeypatch.setattr(pd, 'read_csv', mock_read_csv)
        
        with pytest.raises(FileNotFoundError):
            data_processor.load_datasets()
    
    def test_standardize_values(self, data_processor):
        """Test standardizzazione valori categorici"""
        test_data = pd.DataFrame({
            'Sex': ['f', 'm', 'F', 'M'],
            'Jaundice': ['yes', 'no', 'Yes', 'No'],
            'Family_mem_with_ASD': ['yes', 'no', 'Yes', 'No'],
            'ASD_traits': ['YES', 'NO', 'Yes', 'No'],
            'Ethnicity': ['middle eastern', 'asian', 'Middle Eastern ', 'Asian'],
            'Who_completed_the_test': ['family member', 'Health care professional', 'Family member', 'Health Care Professional']
        })
        
        standardized = data_processor._standardize_values(test_data)
        
        assert all(standardized['Sex'].isin(['F', 'M']))
        assert all(standardized['Jaundice'].isin(['Yes', 'No']))
        assert all(standardized['Family_mem_with_ASD'].isin(['Yes', 'No']))
        assert all(standardized['ASD_traits'].isin(['Yes', 'No']))
        assert all(standardized['Ethnicity'].isin(['Middle Eastern', 'Asian']))
    
    def test_prepare_features(self, data_processor, sample_data):
        """Test preparazione features per il training"""
        data_processor.processed_data = sample_data
        X, y = data_processor.prepare_features()
        
        assert isinstance(X, np.ndarray)
        assert isinstance(y, np.ndarray)
        assert len(X) == len(y)
        assert X.shape[1] > len(sample_data.columns) - 1  # One-hot encoding aggiunge colonne
        assert data_processor.feature_columns is not None
        assert 'ASD_traits' in data_processor.label_encoders
    
    def test_prepare_features_no_data(self, data_processor):
        """Test prepare_features senza dati"""
        with pytest.raises(ValueError, match="Nessun dato disponibile"):
            data_processor.prepare_features()
    
    def test_split_data(self, data_processor, sample_data):
        """Test split dei dati in train/test"""
        data_processor.processed_data = sample_data
        X, y = data_processor.prepare_features()
        
        X_train, X_test, y_train, y_test = data_processor.split_data(X, y, test_size=0.2)
        
        assert len(X_train) + len(X_test) == len(X)
        assert len(y_train) + len(y_test) == len(y)
        assert X_train.shape[1] == X_test.shape[1]
        # Verifica che i dati siano scalati
        assert abs(X_train.mean()) < 1
        assert abs(X_train.std() - 1) < 0.5
    
    def test_get_analytics_data(self, data_processor, sample_data):
        """Test generazione dati analitici"""
        data_processor.processed_data = sample_data
        analytics = data_processor.get_analytics_data()
        
        assert 'total_cases' in analytics
        assert 'asd_percentage' in analytics
        assert 'gender_distribution' in analytics
        assert 'ethnicity_distribution' in analytics
        assert 'age_distribution' in analytics
        assert 'jaundice_correlation' in analytics
        assert 'family_history_correlation' in analytics
        assert 'qchat_scores' in analytics
        assert 'questions_analysis' in analytics
        
        assert analytics['total_cases'] == len(sample_data)
        assert 0 <= analytics['asd_percentage'] <= 100
    
    def test_get_analytics_data_no_data(self, data_processor):
        """Test analytics senza dati"""
        with pytest.raises(ValueError, match="Nessun dato disponibile"):
            data_processor.get_analytics_data()
    
    def test_calculate_jaundice_correlation(self, data_processor, sample_data):
        """Test calcolo correlazione ittero"""
        data_processor.processed_data = sample_data
        correlation = data_processor._calculate_jaundice_correlation()
        
        assert 'with_jaundice' in correlation
        assert 'without_jaundice' in correlation
        assert 0 <= correlation['with_jaundice'] <= 100
        assert 0 <= correlation['without_jaundice'] <= 100
    
    def test_calculate_family_correlation(self, data_processor, sample_data):
        """Test calcolo correlazione storia familiare"""
        data_processor.processed_data = sample_data
        correlation = data_processor._calculate_family_correlation()
        
        assert 'with_family_history' in correlation
        assert 'without_family_history' in correlation
        assert 0 <= correlation['with_family_history'] <= 100
        assert 0 <= correlation['without_family_history'] <= 100
    
    def test_analyze_questions(self, data_processor, sample_data):
        """Test analisi risposte domande"""
        data_processor.processed_data = sample_data
        analysis = data_processor._analyze_questions()
        
        questions = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10']
        for q in questions:
            assert q in analysis
            assert isinstance(analysis[q], (int, np.integer))
            assert analysis[q] >= 0
    
    def test_save_processor(self, data_processor, sample_data, temp_dir):
        """Test salvataggio processor"""
        data_processor.processed_data = sample_data
        data_processor.prepare_features()
        
        filepath = os.path.join(temp_dir, 'test_processor.pkl')
        data_processor.save_processor(filepath)
        
        assert os.path.exists(filepath)
        assert os.path.getsize(filepath) > 0
    
    def test_load_processor(self, data_processor, sample_data, temp_dir):
        """Test caricamento processor"""
        # Prima salva
        data_processor.processed_data = sample_data
        X, y = data_processor.prepare_features()
        
        filepath = os.path.join(temp_dir, 'test_processor.pkl')
        data_processor.save_processor(filepath)
        
        # Poi carica
        loaded_processor = DataProcessor.load_processor(filepath)
        
        assert loaded_processor.feature_columns == data_processor.feature_columns
        assert len(loaded_processor.label_encoders) == len(data_processor.label_encoders)
        assert loaded_processor.processed_data.shape == data_processor.processed_data.shape
    
    def test_one_hot_encoding_consistency(self, data_processor, sample_data):
        """Test che one-hot encoding sia consistente"""
        data_processor.processed_data = sample_data
        X1, y1 = data_processor.prepare_features()
        features1 = data_processor.feature_columns
        
        # Prepara di nuovo con gli stessi dati
        data_processor.processed_data = sample_data
        X2, y2 = data_processor.prepare_features()
        features2 = data_processor.feature_columns
        
        assert features1 == features2
        assert X1.shape == X2.shape
    
    def test_edge_cases(self, data_processor):
        """Test casi limite"""
        # Dataset con una sola riga
        single_row = pd.DataFrame({
            'A1': [1], 'A2': [0], 'A3': [1], 'A4': [0], 'A5': [1],
            'A6': [0], 'A7': [1], 'A8': [0], 'A9': [1], 'A10': [0],
            'Age_Mons': [24], 'Qchat-10-Score': [5],
            'Sex': ['M'], 'Ethnicity': ['Asian'], 'Jaundice': ['No'],
            'Family_mem_with_ASD': ['Yes'], 'Who_completed_the_test': ['Self'],
            'ASD_traits': ['Yes']
        })
        
        data_processor.processed_data = single_row
        X, y = data_processor.prepare_features()
        
        assert len(X) == 1
        assert len(y) == 1