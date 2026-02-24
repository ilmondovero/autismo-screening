import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, recall_score, precision_score, f1_score, confusion_matrix
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.callbacks import EarlyStopping
import pickle
import os
from typing import Dict, Any, Tuple
import logging

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Gestisce il training e la valutazione dei modelli ML per la predizione ASD"""
    
    def __init__(self):
        self.models = {}
        self.results = pd.DataFrame()
        self.best_model = None
        self.best_model_name = None
        
    def train_all_models(self, X_train: np.ndarray, y_train: np.ndarray, 
                        X_test: np.ndarray, y_test: np.ndarray) -> pd.DataFrame:
        """Addestra tutti i modelli e confronta le performance"""
        logger.info("Inizio training di tutti i modelli...")
        
        # Logistic Regression
        self._train_and_evaluate("Logistic Regression", LogisticRegression(), 
                                X_train, y_train, X_test, y_test)
        
        # Decision Tree
        self._train_and_evaluate("Decision Tree", DecisionTreeClassifier(), 
                                X_train, y_train, X_test, y_test)
        
        # Random Forest
        self._train_and_evaluate("Random Forest", RandomForestClassifier(), 
                                X_train, y_train, X_test, y_test)
        
        # XGBoost
        self._train_and_evaluate("XGBoost", XGBClassifier(use_label_encoder=False, eval_metric='logloss'), 
                                X_train, y_train, X_test, y_test)
        
        # Gradient Boosting
        self._train_and_evaluate("Gradient Boosting", GradientBoostingClassifier(), 
                                X_train, y_train, X_test, y_test)
        
        # AdaBoost
        self._train_and_evaluate("AdaBoost", AdaBoostClassifier(), 
                                X_train, y_train, X_test, y_test)
        
        # SVM
        self._train_and_evaluate("SVM", SVC(), 
                                X_train, y_train, X_test, y_test)
        
        # Neural Network
        self._train_neural_network(X_train, y_train, X_test, y_test)
        
        # Seleziona il modello migliore
        self._select_best_model()
        
        return self.results
    
    def _train_and_evaluate(self, name: str, model: Any, 
                           X_train: np.ndarray, y_train: np.ndarray,
                           X_test: np.ndarray, y_test: np.ndarray):
        """Addestra e valuta un singolo modello"""
        logger.info(f"Training {name}...")
        
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        metrics = self._calculate_metrics(y_test, y_pred)
        metrics['name'] = name
        
        self.models[name] = model
        self.results = pd.concat([self.results, pd.DataFrame([metrics])], ignore_index=True)
        
        logger.info(f"{name} - Accuracy: {metrics['accuracy']:.3f}")
    
    def _train_neural_network(self, X_train: np.ndarray, y_train: np.ndarray,
                             X_test: np.ndarray, y_test: np.ndarray):
        """Addestra la rete neurale"""
        logger.info("Training Neural Network...")
        
        model = Sequential([
            Dense(64, activation="relu", input_dim=X_train.shape[1]),
            Dense(64, activation="relu"),
            Dense(1, activation="sigmoid")
        ])
        
        model.compile(optimizer="Adam", loss="binary_crossentropy", metrics=["accuracy"])
        
        callback = EarlyStopping(
            monitor="val_loss",
            min_delta=0.001,
            patience=10,
            verbose=0,
            mode="auto"
        )
        
        model.fit(X_train, y_train, 
                 batch_size=20, 
                 epochs=100, 
                 validation_split=0.2, 
                 callbacks=[callback],
                 verbose=0)
        
        y_prob = model.predict(X_test, verbose=0)
        y_pred = (y_prob > 0.5).astype(int).flatten()
        
        metrics = self._calculate_metrics(y_test, y_pred)
        metrics['name'] = "Neural Network"
        
        self.models["Neural Network"] = model
        self.results = pd.concat([self.results, pd.DataFrame([metrics])], ignore_index=True)
        
        logger.info(f"Neural Network - Accuracy: {metrics['accuracy']:.3f}")
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calcola le metriche di valutazione"""
        return {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred),
            'recall': recall_score(y_true, y_pred),
            'f1': f1_score(y_true, y_pred)
        }
    
    def _select_best_model(self):
        """Seleziona il modello con le migliori performance"""
        self.results.set_index('name', inplace=True)
        best_idx = self.results['f1'].idxmax()
        
        self.best_model_name = best_idx
        self.best_model = self.models[best_idx]
        
        logger.info(f"Miglior modello: {self.best_model_name} con F1 score: {self.results.loc[best_idx, 'f1']:.3f}")
    
    def predict_single(self, features: np.ndarray) -> Tuple[int, float]:
        """Predice un singolo caso"""
        if self.best_model is None:
            raise ValueError("Nessun modello addestrato. Esegui prima train_all_models()")
        
        if self.best_model_name == "Neural Network":
            prob = self.best_model.predict(features.reshape(1, -1), verbose=0)[0][0]
            prediction = int(prob > 0.5)
        else:
            prediction = self.best_model.predict(features.reshape(1, -1))[0]
            # Calcola la probabilità se disponibile
            if hasattr(self.best_model, 'predict_proba'):
                prob = self.best_model.predict_proba(features.reshape(1, -1))[0][1]
            else:
                prob = float(prediction)
        
        return prediction, prob
    
    def get_model_comparison(self) -> Dict[str, Any]:
        """Restituisce il confronto tra i modelli per la dashboard"""
        comparison = {
            'models': self.results.index.tolist(),
            'accuracy': self.results['accuracy'].tolist(),
            'precision': self.results['precision'].tolist(),
            'recall': self.results['recall'].tolist(),
            'f1': self.results['f1'].tolist(),
            'best_model': self.best_model_name
        }
        
        return comparison
    
    def save_models(self, filepath: str = None):
        """Salva tutti i modelli addestrati"""
        if filepath is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filepath = os.path.join(base, 'data', 'models.pkl')

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Salva solo i modelli sklearn/xgboost (non keras)
        sklearn_models = {k: v for k, v in self.models.items() if k != "Neural Network"}

        models_data = {
            'models': sklearn_models,
            'results': self.results,
            'best_model_name': self.best_model_name
        }

        with open(filepath, 'wb') as f:
            pickle.dump(models_data, f)

        # Salva il modello keras separatamente se esiste
        if "Neural Network" in self.models:
            keras_path = os.path.join(os.path.dirname(filepath), 'neural_network.h5')
            self.models["Neural Network"].save(keras_path)

        logger.info(f"Modelli salvati in {filepath}")

    @classmethod
    def load_models(cls, filepath: str = None):
        """Carica i modelli salvati"""
        if filepath is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filepath = os.path.join(base, 'data', 'models.pkl')

        with open(filepath, 'rb') as f:
            models_data = pickle.load(f)

        trainer = cls()
        trainer.models = models_data['models']
        trainer.results = models_data['results']
        trainer.best_model_name = models_data['best_model_name']

        # Carica il modello keras se esiste
        keras_path = os.path.join(os.path.dirname(filepath), 'neural_network.h5')
        if os.path.exists(keras_path):
            from tensorflow.keras.models import load_model
            trainer.models["Neural Network"] = load_model(keras_path)

        trainer.best_model = trainer.models[trainer.best_model_name]

        logger.info(f"Modelli caricati da {filepath}")
        return trainer