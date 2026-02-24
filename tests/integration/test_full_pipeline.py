"""
Test di integrazione per il pipeline completo
"""
import pytest
import json
import os
import tempfile
from unittest.mock import patch

from backend.models.data_processor import DataProcessor
from backend.models.model_trainer import ModelTrainer


@pytest.mark.integration
class TestFullPipeline:
    """Test di integrazione per l'intero pipeline"""
    
    def test_complete_pipeline(self, sample_data, temp_dir):
        """Test completo del pipeline: data -> training -> prediction"""
        # 1. Data Processing
        processor = DataProcessor()
        processor.processed_data = sample_data
        
        # 2. Feature preparation
        X, y = processor.prepare_features()
        assert X.shape[0] == len(sample_data)
        assert len(y) == len(sample_data)
        
        # 3. Data splitting
        X_train, X_test, y_train, y_test = processor.split_data(X, y, test_size=0.3)
        assert len(X_train) + len(X_test) == len(X)
        
        # 4. Model training (solo alcuni modelli per velocità)
        trainer = ModelTrainer()
        
        # Test con modelli veloci
        from sklearn.linear_model import LogisticRegression
        from sklearn.tree import DecisionTreeClassifier
        
        trainer._train_and_evaluate("Logistic Regression", 
                                   LogisticRegression(random_state=42, max_iter=100),
                                   X_train, y_train, X_test, y_test)
        
        trainer._train_and_evaluate("Decision Tree", 
                                   DecisionTreeClassifier(random_state=42, max_depth=5),
                                   X_train, y_train, X_test, y_test)
        
        trainer._select_best_model()
        
        # 5. Prediction
        test_features = X_test[0]
        prediction, probability = trainer.predict_single(test_features)
        
        assert prediction in [0, 1]
        assert 0 <= probability <= 1
        
        # 6. Save and load
        processor.save_processor(os.path.join(temp_dir, 'processor.pkl'))
        trainer.save_models(os.path.join(temp_dir, 'models.pkl'))
        
        # 7. Load and verify
        loaded_processor = DataProcessor.load_processor(os.path.join(temp_dir, 'processor.pkl'))
        loaded_trainer = ModelTrainer.load_models(os.path.join(temp_dir, 'models.pkl'))
        
        assert loaded_processor.feature_columns == processor.feature_columns
        assert loaded_trainer.best_model_name == trainer.best_model_name
        
        # 8. Prediction with loaded models
        prediction2, probability2 = loaded_trainer.predict_single(test_features)
        assert prediction2 == prediction
        assert abs(probability2 - probability) < 0.01  # Piccola tolleranza
    
    def test_api_integration(self, client, sample_data):
        """Test di integrazione delle API"""
        # Mock dei modelli per evitare training reale
        with patch('backend.api.routes.processor') as mock_processor, \
             patch('backend.api.routes.trainer') as mock_trainer:
            
            # Setup mock processor
            mock_processor.get_analytics_data.return_value = {
                'total_cases': len(sample_data),
                'asd_percentage': 50.0,
                'gender_distribution': {'M': 60, 'F': 40},
                'ethnicity_distribution': {'White European': 50},
                'age_distribution': {24: 30, 36: 40},
                'jaundice_correlation': {'with_jaundice': 70.0, 'without_jaundice': 30.0},
                'family_history_correlation': {'with_family_history': 80.0, 'without_family_history': 20.0},
                'qchat_scores': {3: 10, 4: 20, 5: 30},
                'questions_analysis': {'A1': 40, 'A2': 35}
            }
            
            # Setup mock trainer
            mock_trainer.get_model_comparison.return_value = {
                'models': ['XGBoost', 'Random Forest'],
                'accuracy': [0.95, 0.93],
                'precision': [0.94, 0.92],
                'recall': [0.93, 0.91],
                'f1': [0.935, 0.915],
                'best_model': 'XGBoost'
            }
            
            mock_processor.feature_columns = ['A1', 'A2', 'Age_Mons', 'Sex']
            mock_processor.label_encoders = {
                'ASD_traits': type('MockLE', (), {'inverse_transform': lambda self, x: ['Yes']})(),
                'Sex': type('MockLE', (), {'transform': lambda self, x: [0]})(),
                'Jaundice': type('MockLE', (), {'transform': lambda self, x: [0]})(),
                'Family_mem_with_ASD': type('MockLE', (), {'transform': lambda self, x: [0]})()
            }
            mock_processor.scaler = type('MockScaler', (), {'transform': lambda self, x: [[0.1, 0.2, 0.3, 0.4]]})()
            mock_trainer.predict_single.return_value = (1, 0.8)
            
            # Test API endpoints in sequence
            
            # 1. Health check
            response = client.get('/api/health')
            assert response.status_code == 200
            
            # 2. Analytics
            response = client.get('/api/analytics')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'data' in data
            
            # 3. Model comparison
            response = client.get('/api/models/comparison')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['best_model'] == 'XGBoost'
            
            # 4. Questions
            response = client.get('/api/questions')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'questions' in data
            
            # 5. Prediction
            prediction_data = {
                'A1': 1, 'A2': 0, 'A3': 1, 'A4': 0, 'A5': 1,
                'A6': 0, 'A7': 1, 'A8': 0, 'A9': 1, 'A10': 0,
                'Age_Mons': 24, 'Sex': 'M', 'Ethnicity': 'White European',
                'Jaundice': 'No', 'Family_mem_with_ASD': 'No',
                'Who_completed_the_test': 'Family Member'
            }
            
            response = client.post('/api/predict',
                                 data=json.dumps(prediction_data),
                                 headers={'Content-Type': 'application/json'})
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'prediction' in data
            assert 'probability' in data
    
    def test_frontend_integration(self, client):
        """Test di integrazione per le pagine frontend"""
        # Test tutte le pagine principali
        pages = ['/', '/dashboard', '/predict', '/about']
        
        for page in pages:
            response = client.get(page)
            assert response.status_code == 200
            assert b'<!DOCTYPE html>' in response.data
            assert b'Autismo Screening Tool' in response.data
    
    def test_data_flow_consistency(self, sample_data):
        """Test consistenza del flusso dati"""
        processor = DataProcessor()
        processor.processed_data = sample_data
        
        # Test multiple runs producono risultati consistenti
        X1, y1 = processor.prepare_features()
        X2, y2 = processor.prepare_features()
        
        assert X1.shape == X2.shape
        assert (y1 == y2).all()
        assert processor.feature_columns is not None
        
        # Test che analytics siano consistenti
        analytics1 = processor.get_analytics_data()
        analytics2 = processor.get_analytics_data()
        
        assert analytics1['total_cases'] == analytics2['total_cases']
        assert analytics1['asd_percentage'] == analytics2['asd_percentage']
    
    @pytest.mark.slow
    def test_performance_integration(self, sample_data):
        """Test di performance per operazioni critiche"""
        import time
        
        processor = DataProcessor()
        processor.processed_data = sample_data
        
        # Test velocità preprocessing
        start_time = time.time()
        X, y = processor.prepare_features()
        preprocessing_time = time.time() - start_time
        
        # Dovrebbe essere veloce per dataset di test
        assert preprocessing_time < 5.0  # secondi
        
        # Test velocità analytics
        start_time = time.time()
        analytics = processor.get_analytics_data()
        analytics_time = time.time() - start_time
        
        assert analytics_time < 2.0  # secondi
    
    def test_error_propagation(self, client):
        """Test propagazione errori nel sistema"""
        # Test API con dati mancanti
        response = client.post('/api/predict',
                             data=json.dumps({'incomplete': 'data'}),
                             headers={'Content-Type': 'application/json'})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
        
        # Test API con JSON malformato
        response = client.post('/api/predict',
                             data='invalid json',
                             headers={'Content-Type': 'application/json'})
        
        # Dovrebbe gestire l'errore gracefully
        assert response.status_code in [400, 500]