import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import pickle
import os
from typing import Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    """Gestisce il caricamento e preprocessing dei dati per l'analisi ASD"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = None
        self.processed_data = None
        
    def load_datasets(self, data_dir: str = None) -> pd.DataFrame:
        """Carica e unisce i tre dataset di screening autismo"""
        try:
            if data_dir is None:
                data_dir = os.environ.get('DATA_DIR', os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

            # Carica i dataset
            d1 = pd.read_csv(os.path.join(data_dir, "Toddler Autism dataset July 2018.csv"))
            d2 = pd.read_csv(os.path.join(data_dir, "data_csv.csv"))
            d3 = pd.read_csv(os.path.join(data_dir, "autism_screening.csv"))
            
            # Preprocessing dataset 1
            d1["Age_Years"] = (d1["Age_Mons"]/12).astype(int)
            d1 = d1.drop(columns=['Case_No', 'Age_Mons'])
            
            # Preprocessing dataset 2
            d2 = d2.dropna()
            # Seleziona le colonne rilevanti: A1-A10, Age_Years, Qchat_10_Score, Sex, Ethnicity, Jaundice, Family_mem_with_ASD, Who_completed_the_test, ASD_traits
            d2_selected = pd.concat([d2.iloc[:, 1:11], d2.iloc[:, [12, 13, 22, 23, 24, 25, 26, 27]]], axis=1)
            
            # Preprocessing dataset 3
            d3 = d3.dropna()
            d3["Age_Years"] = (d3["age"]/12).astype(int)
            # Rinomina le colonne per allinearle
            d3_cols_mapping = {
                'A1_Score': 'A1', 'A2_Score': 'A2', 'A3_Score': 'A3', 'A4_Score': 'A4', 'A5_Score': 'A5',
                'A6_Score': 'A6', 'A7_Score': 'A7', 'A8_Score': 'A8', 'A9_Score': 'A9', 'A10_Score': 'A10',
                'result': 'Qchat-10-Score', 'gender': 'Sex', 'ethnicity': 'Ethnicity', 
                'jundice': 'Jaundice', 'austim': 'Family_mem_with_ASD', 'relation': 'Who_completed_the_test',
                'Class/ASD': 'ASD_traits'
            }
            d3 = d3.rename(columns=d3_cols_mapping)
            # Seleziona le colonne necessarie
            d3_selected = d3[['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10', 
                            'Age_Years', 'Qchat-10-Score', 'Sex', 'Ethnicity', 'Jaundice', 
                            'Family_mem_with_ASD', 'Who_completed_the_test', 'ASD_traits']]
            
            # Rinomina le colonne del dataset 1 per allinearle  
            d1_new_cols = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10', 
                          'Qchat-10-Score', 'Sex', 'Ethnicity', 'Jaundice', 'Family_mem_with_ASD', 
                          'Who_completed_the_test', 'ASD_traits', 'Age_Years']
            d1.columns = d1_new_cols
            
            # Riordina le colonne di tutti i dataset
            column_order = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10', 
                           'Age_Years', 'Qchat-10-Score', 'Sex', 'Ethnicity', 'Jaundice', 
                           'Family_mem_with_ASD', 'Who_completed_the_test', 'ASD_traits']
            
            d1 = d1[column_order]
            d2_selected.columns = column_order
            d3_selected = d3_selected[column_order]
            
            # Unisci i dataset
            data = pd.concat([d1, d2_selected, d3_selected], axis=0, ignore_index=True)
            
            # Standardizza i valori
            data = self._standardize_values(data)
            
            self.processed_data = data
            logger.info(f"Dataset caricati con successo. Shape: {data.shape}")
            return data
            
        except Exception as e:
            logger.error(f"Errore nel caricamento dei dataset: {str(e)}")
            raise
            
    def _standardize_values(self, data: pd.DataFrame) -> pd.DataFrame:
        """Standardizza i valori categorici nel dataset"""
        replacements = {
            'Sex': {'f': 'F', 'm': 'M'},
            'Jaundice': {'yes': 'Yes', 'no': 'No'},
            'Family_mem_with_ASD': {'yes': 'Yes', 'no': 'No'},
            'ASD_traits': {'YES': 'Yes', 'NO': 'No'},
            'Ethnicity': {
                'middle eastern': 'Middle Eastern',
                'Middle Eastern ': 'Middle Eastern',
                'mixed': 'Mixed',
                'asian': 'Asian',
                'black': 'Black',
                'south asian': 'South Asian',
                'PaciFica': 'Pacifica',
                'Pasifika': 'Pacifica'
            },
            'Who_completed_the_test': {
                'Health care professional': 'Health Care Professional',
                'family member': 'Family Member',
                'Family member': 'Family Member'
            }
        }
        
        for col, mapping in replacements.items():
            if col in data.columns:
                data[col] = data[col].replace(mapping)
                
        return data
    
    def prepare_features(self, data: pd.DataFrame = None) -> Tuple[np.ndarray, np.ndarray]:
        """Prepara le features per il training dei modelli"""
        if data is None:
            data = self.processed_data
            
        if data is None:
            raise ValueError("Nessun dato disponibile. Esegui prima load_datasets()")
            
        # Separa features e target
        X = data.drop("ASD_traits", axis=1)
        y = data["ASD_traits"]
        
        # One-hot encoding
        X = pd.get_dummies(X, columns=["Ethnicity", "Who_completed_the_test"], drop_first=True)
        
        # Label encoding per variabili binarie
        le_y = LabelEncoder()
        y = le_y.fit_transform(y)
        self.label_encoders['ASD_traits'] = le_y
        
        for col in ['Sex', 'Jaundice', 'Family_mem_with_ASD']:
            if col in X.columns:
                le = LabelEncoder()
                X[col] = le.fit_transform(X[col])
                self.label_encoders[col] = le
                
        self.feature_columns = X.columns.tolist()
        return X.values, y
    
    def split_data(self, X: np.ndarray, y: np.ndarray, 
                   test_size: float = 0.2, random_state: int = 69) -> Tuple[np.ndarray, ...]:
        """Split dei dati in train e test set con scaling"""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # Scaling
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def get_analytics_data(self) -> Dict[str, Any]:
        """Restituisce i dati per le analitiche della dashboard"""
        if self.processed_data is None:
            raise ValueError("Nessun dato disponibile. Esegui prima load_datasets()")
            
        analytics = {
            'total_cases': len(self.processed_data),
            'asd_percentage': (self.processed_data['ASD_traits'] == 'Yes').mean() * 100,
            'gender_distribution': self.processed_data['Sex'].value_counts().to_dict(),
            'ethnicity_distribution': self.processed_data['Ethnicity'].value_counts().to_dict(),
            'age_distribution': self.processed_data['Age_Years'].value_counts().sort_index().to_dict(),
            'jaundice_correlation': self._calculate_jaundice_correlation(),
            'family_history_correlation': self._calculate_family_correlation(),
            'qchat_scores': self.processed_data['Qchat-10-Score'].value_counts().sort_index().to_dict(),
            'questions_analysis': self._analyze_questions()
        }
        
        return analytics
    
    def _calculate_jaundice_correlation(self) -> Dict[str, float]:
        """Calcola la correlazione tra ittero e ASD"""
        data = self.processed_data
        jaundice_yes = data[data['Jaundice'] == 'Yes']
        jaundice_no = data[data['Jaundice'] == 'No']
        
        return {
            'with_jaundice': (jaundice_yes['ASD_traits'] == 'Yes').mean() * 100,
            'without_jaundice': (jaundice_no['ASD_traits'] == 'Yes').mean() * 100
        }
    
    def _calculate_family_correlation(self) -> Dict[str, float]:
        """Calcola la correlazione tra storia familiare e ASD"""
        data = self.processed_data
        family_yes = data[data['Family_mem_with_ASD'] == 'Yes']
        family_no = data[data['Family_mem_with_ASD'] == 'No']
        
        return {
            'with_family_history': (family_yes['ASD_traits'] == 'Yes').mean() * 100,
            'without_family_history': (family_no['ASD_traits'] == 'Yes').mean() * 100
        }
    
    def _analyze_questions(self) -> Dict[str, int]:
        """Analizza le risposte alle domande Q-Chat"""
        asd_data = self.processed_data[self.processed_data['ASD_traits'] == 'Yes']
        questions = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10']
        
        return {q: int(asd_data[q].sum()) for q in questions}
    
    def save_processor(self, filepath: str = None):
        """Salva il processore e i suoi componenti"""
        if filepath is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filepath = os.path.join(base, 'data', 'data_processor.pkl')
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        processor_data = {
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_columns': self.feature_columns,
            'processed_data': self.processed_data
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(processor_data, f)
            
        logger.info(f"DataProcessor salvato in {filepath}")
    
    @classmethod
    def load_processor(cls, filepath: str = None):
        """Carica un processore salvato"""
        if filepath is None:
            base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            filepath = os.path.join(base, 'data', 'data_processor.pkl')
        with open(filepath, 'rb') as f:
            processor_data = pickle.load(f)
            
        processor = cls()
        processor.scaler = processor_data['scaler']
        processor.label_encoders = processor_data['label_encoders']
        processor.feature_columns = processor_data['feature_columns']
        processor.processed_data = processor_data['processed_data']
        
        logger.info(f"DataProcessor caricato da {filepath}")
        return processor