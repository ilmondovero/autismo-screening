"""
Test per il modulo model_trainer.py
"""
import pytest
import pandas as pd
import numpy as np
import os
from unittest.mock import Mock, patch, MagicMock

from backend.models.model_trainer import ModelTrainer


class TestModelTrainer:
    """Test suite per la classe ModelTrainer"""
    
    def test_init(self):
        """Test inizializzazione ModelTrainer"""
        trainer = ModelTrainer()
        
        assert isinstance(trainer.models, dict)
        assert len(trainer.models) == 0
        assert isinstance(trainer.results, pd.DataFrame)
        assert len(trainer.results) == 0
        assert trainer.best_model is None
        assert trainer.best_model_name is None
    
    def test_calculate_metrics(self, model_trainer):
        """Test calcolo metriche"""
        y_true = np.array([0, 1, 1, 0, 1, 0])
        y_pred = np.array([0, 1, 0, 0, 1, 1])
        
        metrics = model_trainer._calculate_metrics(y_true, y_pred)
        
        assert 'accuracy' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'f1' in metrics
        
        # Verifica che i valori siano nel range [0, 1]
        for metric in metrics.values():
            assert 0 <= metric <= 1
    
    def test_train_and_evaluate_logistic_regression(self, model_trainer):
        """Test training Logistic Regression"""
        # Crea dati di esempio
        np.random.seed(42)
        X_train = np.random.rand(100, 10)
        y_train = np.random.randint(0, 2, 100)
        X_test = np.random.rand(20, 10)
        y_test = np.random.randint(0, 2, 20)
        
        from sklearn.linear_model import LogisticRegression
        model = LogisticRegression(random_state=42)
        
        model_trainer._train_and_evaluate("Test LR", model, X_train, y_train, X_test, y_test)
        
        assert "Test LR" in model_trainer.models
        assert len(model_trainer.results) == 1
        assert model_trainer.results.iloc[0]['name'] == "Test LR"
    
    @patch('backend.models.model_trainer.Sequential')
    @patch('backend.models.model_trainer.Dense')
    @patch('backend.models.model_trainer.EarlyStopping')
    def test_train_neural_network(self, mock_early_stopping, mock_dense, mock_sequential, model_trainer):
        """Test training Neural Network"""
        # Mock del modello Keras
        mock_model = MagicMock()
        mock_model.fit.return_value = None
        mock_model.predict.return_value = np.array([[0.3], [0.7], [0.2], [0.8]])
        mock_sequential.return_value = mock_model
        
        X_train = np.random.rand(100, 10)
        y_train = np.random.randint(0, 2, 100)
        X_test = np.random.rand(4, 10)
        y_test = np.array([0, 1, 0, 1])
        
        model_trainer._train_neural_network(X_train, y_train, X_test, y_test)
        
        assert "Neural Network" in model_trainer.models
        assert len(model_trainer.results) == 1
        assert model_trainer.results.iloc[0]['name'] == "Neural Network"
    
    def test_train_all_models_basic(self, model_trainer):
        """Test training di base di tutti i modelli (ridotto per velocità)"""
        # Dati di test più piccoli per velocità
        np.random.seed(42)
        X_train = np.random.rand(50, 5)
        y_train = np.random.randint(0, 2, 50)
        X_test = np.random.rand(10, 5)
        y_test = np.random.randint(0, 2, 10)
        
        # Testa solo alcuni modelli per velocità
        from sklearn.linear_model import LogisticRegression
        from sklearn.tree import DecisionTreeClassifier
        
        model_trainer._train_and_evaluate("Logistic Regression", 
                                         LogisticRegression(random_state=42),
                                         X_train, y_train, X_test, y_test)
        
        model_trainer._train_and_evaluate("Decision Tree", 
                                         DecisionTreeClassifier(random_state=42),
                                         X_train, y_train, X_test, y_test)
        
        model_trainer._select_best_model()
        
        assert len(model_trainer.models) == 2
        assert len(model_trainer.results) == 2
        assert model_trainer.best_model is not None
        assert model_trainer.best_model_name is not None
    
    def test_select_best_model(self, model_trainer):
        """Test selezione del modello migliore"""
        # Crea risultati fittizi
        results = pd.DataFrame({
            'name': ['Model A', 'Model B', 'Model C'],
            'accuracy': [0.85, 0.90, 0.88],
            'precision': [0.80, 0.85, 0.83],
            'recall': [0.75, 0.82, 0.80],
            'f1': [0.77, 0.83, 0.81]
        })
        
        model_trainer.results = results
        model_trainer.models = {
            'Model A': Mock(),
            'Model B': Mock(),
            'Model C': Mock()
        }
        
        model_trainer._select_best_model()
        
        assert model_trainer.best_model_name == 'Model B'
        assert model_trainer.best_model == model_trainer.models['Model B']
    
    def test_predict_single_sklearn(self, model_trainer):
        """Test predizione singola con modello sklearn"""
        from sklearn.linear_model import LogisticRegression
        
        # Addestra un modello semplice
        X = np.random.rand(100, 5)
        y = np.random.randint(0, 2, 100)
        model = LogisticRegression(random_state=42)
        model.fit(X, y)
        
        model_trainer.best_model = model
        model_trainer.best_model_name = "Logistic Regression"
        
        # Test predizione
        features = np.random.rand(5)
        prediction, probability = model_trainer.predict_single(features)
        
        assert prediction in [0, 1]
        assert 0 <= probability <= 1
    
    def test_predict_single_neural_network(self, model_trainer):
        """Test predizione singola con Neural Network"""
        mock_model = MagicMock()
        mock_model.predict.return_value = np.array([[0.7]])
        
        model_trainer.best_model = mock_model
        model_trainer.best_model_name = "Neural Network"
        
        features = np.random.rand(5)
        prediction, probability = model_trainer.predict_single(features)
        
        assert prediction in [0, 1]
        assert 0 <= probability <= 1
    
    def test_predict_single_no_model(self, model_trainer):
        """Test predizione senza modello addestrato"""
        features = np.random.rand(5)
        
        with pytest.raises(ValueError, match="Nessun modello addestrato"):
            model_trainer.predict_single(features)
    
    def test_get_model_comparison(self, model_trainer):
        """Test generazione confronto modelli"""
        # Crea risultati fittizi
        results = pd.DataFrame({
            'accuracy': [0.85, 0.90, 0.88],
            'precision': [0.80, 0.85, 0.83],
            'recall': [0.75, 0.82, 0.80],
            'f1': [0.77, 0.83, 0.81]
        }, index=['Model A', 'Model B', 'Model C'])
        
        model_trainer.results = results
        model_trainer.best_model_name = 'Model B'
        
        comparison = model_trainer.get_model_comparison()
        
        assert 'models' in comparison
        assert 'accuracy' in comparison
        assert 'precision' in comparison
        assert 'recall' in comparison
        assert 'f1' in comparison
        assert 'best_model' in comparison
        
        assert comparison['best_model'] == 'Model B'
        assert len(comparison['models']) == 3
    
    def test_save_models(self, model_trainer, temp_dir):
        """Test salvataggio modelli"""
        from sklearn.linear_model import LogisticRegression
        
        # Crea alcuni modelli
        model1 = LogisticRegression()
        model1.fit(np.random.rand(10, 5), np.random.randint(0, 2, 10))
        
        model_trainer.models = {
            'Logistic Regression': model1,
            'Neural Network': Mock()  # Mock per evitare keras
        }
        model_trainer.results = pd.DataFrame({
            'accuracy': [0.85, 0.90],
            'precision': [0.80, 0.85],
            'recall': [0.75, 0.82],
            'f1': [0.77, 0.83]
        }, index=['Logistic Regression', 'Neural Network'])
        model_trainer.best_model_name = 'Neural Network'
        
        filepath = os.path.join(temp_dir, 'test_models.pkl')
        model_trainer.save_models(filepath)
        
        assert os.path.exists(filepath)
        assert os.path.getsize(filepath) > 0
    
    @patch('backend.models.model_trainer.load_model')
    def test_load_models(self, mock_load_model, model_trainer, temp_dir):
        """Test caricamento modelli"""
        from sklearn.linear_model import LogisticRegression
        
        # Prima salva
        model1 = LogisticRegression()
        model1.fit(np.random.rand(10, 5), np.random.randint(0, 2, 10))
        
        model_trainer.models = {'Logistic Regression': model1}
        model_trainer.results = pd.DataFrame({
            'accuracy': [0.85],
            'precision': [0.80],
            'recall': [0.75],
            'f1': [0.77]
        }, index=['Logistic Regression'])
        model_trainer.best_model_name = 'Logistic Regression'
        
        filepath = os.path.join(temp_dir, 'test_models.pkl')
        model_trainer.save_models(filepath)
        
        # Poi carica
        loaded_trainer = ModelTrainer.load_models(filepath)
        
        assert len(loaded_trainer.models) == 1
        assert 'Logistic Regression' in loaded_trainer.models
        assert loaded_trainer.best_model_name == 'Logistic Regression'
        assert len(loaded_trainer.results) == 1
    
    def test_metrics_edge_cases(self, model_trainer):
        """Test calcolo metriche con casi limite"""
        # Tutti corretti
        y_true = np.array([1, 1, 1, 1])
        y_pred = np.array([1, 1, 1, 1])
        metrics = model_trainer._calculate_metrics(y_true, y_pred)
        assert metrics['accuracy'] == 1.0
        
        # Tutti sbagliati
        y_true = np.array([0, 0, 0, 0])
        y_pred = np.array([1, 1, 1, 1])
        metrics = model_trainer._calculate_metrics(y_true, y_pred)
        assert metrics['accuracy'] == 0.0
        
        # Casi misti
        y_true = np.array([0, 1, 0, 1])
        y_pred = np.array([1, 0, 1, 0])
        metrics = model_trainer._calculate_metrics(y_true, y_pred)
        assert 0 <= metrics['accuracy'] <= 1
    
    def test_results_dataframe_structure(self, model_trainer):
        """Test struttura del DataFrame risultati"""
        from sklearn.linear_model import LogisticRegression
        
        X_train = np.random.rand(50, 5)
        y_train = np.random.randint(0, 2, 50)
        X_test = np.random.rand(10, 5)
        y_test = np.random.randint(0, 2, 10)
        
        model = LogisticRegression(random_state=42)
        model_trainer._train_and_evaluate("Test Model", model, X_train, y_train, X_test, y_test)
        
        assert isinstance(model_trainer.results, pd.DataFrame)
        required_columns = ['name', 'accuracy', 'precision', 'recall', 'f1']
        for col in required_columns:
            assert col in model_trainer.results.columns
        
        assert len(model_trainer.results) == 1
        assert model_trainer.results.iloc[0]['name'] == "Test Model"