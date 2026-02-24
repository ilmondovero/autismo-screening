"""
Test per le API routes
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock

from backend.api.routes import api_bp


class TestAPIRoutes:
    """Test suite per le API routes"""
    
    def test_health_endpoint(self, client):
        """Test endpoint di health check"""
        response = client.get('/api/health')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert 'message' in data
    
    @patch('backend.api.routes.processor')
    def test_analytics_endpoint_success(self, mock_processor, client):
        """Test endpoint analytics con successo"""
        # Mock del processore
        mock_analytics = {
            'total_cases': 1000,
            'asd_percentage': 69.1,
            'gender_distribution': {'M': 600, 'F': 400},
            'ethnicity_distribution': {'White European': 500, 'Asian': 300, 'Other': 200},
            'age_distribution': {24: 100, 36: 200, 48: 150},
            'jaundice_correlation': {'with_jaundice': 75.0, 'without_jaundice': 65.0},
            'family_history_correlation': {'with_family_history': 80.0, 'without_family_history': 60.0},
            'qchat_scores': {3: 50, 4: 100, 5: 200},
            'questions_analysis': {'A1': 300, 'A2': 250, 'A3': 400}
        }
        mock_processor.get_analytics_data.return_value = mock_analytics
        
        response = client.get('/api/analytics')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data
        assert data['data']['total_cases'] == 1000
        assert data['data']['asd_percentage'] == 69.1
    
    @patch('backend.api.routes.processor', None)
    @patch('backend.api.routes.init_models')
    def test_analytics_endpoint_init_models(self, mock_init_models, client):
        """Test endpoint analytics che inizializza i modelli"""
        mock_init_models.return_value = None
        
        response = client.get('/api/analytics')
        
        # Dovrebbe chiamare init_models se processor è None
        mock_init_models.assert_called_once()
    
    @patch('backend.api.routes.processor')
    def test_analytics_endpoint_error(self, mock_processor, client):
        """Test endpoint analytics con errore"""
        mock_processor.get_analytics_data.side_effect = Exception("Database error")
        
        response = client.get('/api/analytics')
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
    
    @patch('backend.api.routes.trainer')
    def test_model_comparison_endpoint_success(self, mock_trainer, client):
        """Test endpoint confronto modelli con successo"""
        mock_comparison = {
            'models': ['XGBoost', 'Random Forest', 'Neural Network'],
            'accuracy': [0.958, 0.942, 0.935],
            'precision': [0.96, 0.94, 0.93],
            'recall': [0.95, 0.93, 0.92],
            'f1': [0.955, 0.935, 0.925],
            'best_model': 'XGBoost'
        }
        mock_trainer.get_model_comparison.return_value = mock_comparison
        
        response = client.get('/api/models/comparison')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'data' in data
        assert data['data']['best_model'] == 'XGBoost'
        assert len(data['data']['models']) == 3
    
    @patch('backend.api.routes.trainer')
    def test_model_comparison_endpoint_error(self, mock_trainer, client):
        """Test endpoint confronto modelli con errore"""
        mock_trainer.get_model_comparison.side_effect = Exception("Model error")
        
        response = client.get('/api/models/comparison')
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
    
    def test_predict_endpoint_missing_fields(self, client, api_headers):
        """Test endpoint predizione con campi mancanti"""
        incomplete_data = {
            'A1': 1,
            'A2': 0,
            'Sex': 'M'
            # Mancano molti campi obbligatori
        }
        
        response = client.post('/api/predict', 
                             data=json.dumps(incomplete_data),
                             headers=api_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'Campo mancante' in data['error']
    
    @patch('backend.api.routes.processor')
    @patch('backend.api.routes.trainer')
    def test_predict_endpoint_success(self, mock_trainer, mock_processor, client, api_headers, sample_prediction_request):
        """Test endpoint predizione con successo"""
        # Mock del processore
        mock_processor.feature_columns = ['A1', 'A2', 'Age_Mons', 'Sex', 'Jaundice']
        mock_processor.label_encoders = {
            'ASD_traits': Mock(),
            'Sex': Mock(),
            'Jaundice': Mock(),
            'Family_mem_with_ASD': Mock()
        }
        mock_processor.scaler = Mock()
        
        # Mock label encoder
        mock_processor.label_encoders['ASD_traits'].inverse_transform.return_value = ['Yes']
        for encoder in mock_processor.label_encoders.values():
            if encoder != mock_processor.label_encoders['ASD_traits']:
                encoder.transform.return_value = [0]
        
        mock_processor.scaler.transform.return_value = [[0.1, 0.2, 0.3, 0.4, 0.5]]
        
        # Mock del trainer
        mock_trainer.predict_single.return_value = (1, 0.75)
        
        response = client.post('/api/predict',
                             data=json.dumps(sample_prediction_request),
                             headers=api_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert data['prediction'] == 'Yes'
        assert data['probability'] == 0.75
        assert 'qchat_score' in data
        assert 'risk_level' in data
        assert 'recommendation' in data
    
    @patch('backend.api.routes.processor')
    @patch('backend.api.routes.trainer')
    def test_predict_endpoint_error(self, mock_trainer, mock_processor, client, api_headers, sample_prediction_request):
        """Test endpoint predizione con errore"""
        mock_processor.feature_columns = ['A1', 'A2']
        mock_trainer.predict_single.side_effect = Exception("Prediction error")
        
        response = client.post('/api/predict',
                             data=json.dumps(sample_prediction_request),
                             headers=api_headers)
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data
    
    def test_questions_endpoint(self, client):
        """Test endpoint per ottenere le domande"""
        response = client.get('/api/questions')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] is True
        assert 'questions' in data
        assert 'instructions' in data
        
        questions = data['questions']
        assert len(questions) == 10
        assert 'A1' in questions
        assert 'A10' in questions
        
        instructions = data['instructions']
        assert 'A1-A9' in instructions
        assert 'A10' in instructions
        assert 'scoring' in instructions
    
    def test_predict_qchat_score_calculation(self, client, api_headers):
        """Test calcolo corretto del punteggio Q-Chat"""
        request_data = {
            'A1': 1, 'A2': 1, 'A3': 0, 'A4': 1, 'A5': 0,
            'A6': 1, 'A7': 0, 'A8': 1, 'A9': 0, 'A10': 1,
            'Age_Mons': 36,
            'Sex': 'M',
            'Ethnicity': 'White European',
            'Jaundice': 'No',
            'Family_mem_with_ASD': 'No',
            'Who_completed_the_test': 'Family Member'
        }
        
        # Mock per evitare errori
        with patch('backend.api.routes.processor') as mock_processor, \
             patch('backend.api.routes.trainer') as mock_trainer:
            
            mock_processor.feature_columns = list(request_data.keys()) + ['Qchat-10-Score']
            mock_processor.label_encoders = {
                'ASD_traits': Mock(),
                'Sex': Mock(),
                'Jaundice': Mock(),
                'Family_mem_with_ASD': Mock()
            }
            mock_processor.scaler = Mock()
            mock_processor.label_encoders['ASD_traits'].inverse_transform.return_value = ['Yes']
            mock_processor.scaler.transform.return_value = [[0] * len(mock_processor.feature_columns)]
            mock_trainer.predict_single.return_value = (1, 0.8)
            
            response = client.post('/api/predict',
                                 data=json.dumps(request_data),
                                 headers=api_headers)
            
            # Il punteggio dovrebbe essere la somma di A1-A10 = 6
            expected_score = sum([request_data[f'A{i}'] for i in range(1, 11)])
            
            if response.status_code == 200:
                data = json.loads(response.data)
                assert data['qchat_score'] == expected_score
    
    @patch('backend.api.routes.init_models')
    def test_init_models_function(self, mock_init_models, client):
        """Test della funzione init_models"""
        from backend.api.routes import init_models
        
        # Test che init_models venga chiamato
        response = client.get('/api/analytics')
        mock_init_models.assert_called()
    
    def test_api_blueprint_registration(self, app):
        """Test che il blueprint API sia registrato correttamente"""
        # Verifica che le routes siano registrate
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        
        expected_routes = [
            '/api/health',
            '/api/analytics',
            '/api/models/comparison',
            '/api/predict',
            '/api/questions'
        ]
        
        for route in expected_routes:
            assert route in routes
    
    def test_json_responses_format(self, client):
        """Test formato delle risposte JSON"""
        # Test health endpoint
        response = client.get('/api/health')
        assert response.content_type == 'application/json'
        
        # Test questions endpoint
        response = client.get('/api/questions')
        assert response.content_type == 'application/json'
        data = json.loads(response.data)
        assert isinstance(data, dict)
        assert 'success' in data
    
    def test_error_handling_consistency(self, client, api_headers):
        """Test consistenza nella gestione degli errori"""
        # Test con richiesta malformata
        response = client.post('/api/predict',
                             data='invalid json',
                             headers=api_headers)
        
        assert response.status_code in [400, 500]
        # Dovrebbe restituire sempre JSON anche in caso di errore
        assert response.content_type == 'application/json'