from flask import Blueprint, jsonify, request
from backend.models.data_processor import DataProcessor
from backend.models.model_trainer import ModelTrainer
import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)

# Crea il blueprint per le API
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Variabili globali per mantenere i modelli in memoria
processor = None
trainer = None


def init_models():
    """Inizializza i modelli caricandoli da disco"""
    global processor, trainer
    try:
        processor = DataProcessor.load_processor()
        trainer = ModelTrainer.load_models()
        logger.info("Modelli caricati con successo")
    except Exception as e:
        logger.error(f"Errore nel caricamento dei modelli: {str(e)}")
        # Se non ci sono modelli salvati, addestra nuovi modelli
        logger.info("Addestramento nuovi modelli...")
        processor = DataProcessor()
        processor.load_datasets()
        X, y = processor.prepare_features()
        X_train, X_test, y_train, y_test = processor.split_data(X, y)
        
        trainer = ModelTrainer()
        trainer.train_all_models(X_train, y_train, X_test, y_test)
        
        processor.save_processor()
        trainer.save_models()


@api_bp.route('/health', methods=['GET'])
def health():
    """Endpoint per verificare lo stato dell'API"""
    return jsonify({'status': 'ok', 'message': 'API is running'})


@api_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """Restituisce i dati analitici per la dashboard"""
    try:
        if processor is None:
            init_models()
            
        analytics = processor.get_analytics_data()
        return jsonify({'success': True, 'data': analytics})
    
    except Exception as e:
        logger.error(f"Errore nel recupero delle analitiche: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/models/comparison', methods=['GET'])
def get_model_comparison():
    """Restituisce il confronto tra i modelli"""
    try:
        if trainer is None:
            init_models()
            
        comparison = trainer.get_model_comparison()
        return jsonify({'success': True, 'data': comparison})
    
    except Exception as e:
        logger.error(f"Errore nel recupero del confronto modelli: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/predict', methods=['POST'])
def predict():
    """Endpoint per la predizione di un singolo caso"""
    try:
        if processor is None or trainer is None:
            init_models()
        
        data = request.get_json()
        
        # Valida i dati di input
        required_fields = [
            'A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10',
            'Age_Years', 'Sex', 'Ethnicity', 'Jaundice', 'Family_mem_with_ASD',
            'Who_completed_the_test'
        ]
        
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False, 
                    'error': f'Campo mancante: {field}'
                }), 400
        
        # Crea un DataFrame con i dati
        input_data = pd.DataFrame([data])
        
        # Calcola il Qchat-10-Score
        qchat_score = sum([int(data[f'A{i}']) for i in range(1, 11)])
        input_data['Qchat-10-Score'] = qchat_score
        
        # Preprocessa i dati come nel training
        # One-hot encoding
        input_data = pd.get_dummies(input_data, 
                                   columns=["Ethnicity", "Who_completed_the_test"], 
                                   drop_first=True)
        
        # Aggiungi colonne mancanti con valore 0
        for col in processor.feature_columns:
            if col not in input_data.columns:
                input_data[col] = 0
        
        # Riordina le colonne
        input_data = input_data[processor.feature_columns]
        
        # Label encoding per variabili binarie
        for col in ['Sex', 'Jaundice', 'Family_mem_with_ASD']:
            if col in processor.label_encoders:
                le = processor.label_encoders[col]
                input_data[col] = le.transform(input_data[col])
        
        # Scala i dati
        input_scaled = processor.scaler.transform(input_data.values)
        
        # Fai la predizione
        prediction, probability = trainer.predict_single(input_scaled[0])
        
        # Decodifica la predizione
        asd_traits = processor.label_encoders['ASD_traits'].inverse_transform([prediction])[0]
        
        result = {
            'success': True,
            'prediction': asd_traits,
            'probability': float(probability),
            'qchat_score': qchat_score,
            'risk_level': 'Alto' if asd_traits == 'Yes' else 'Basso',
            'recommendation': 'Si consiglia una valutazione professionale.' if asd_traits == 'Yes' 
                            else 'Nessun tratto ASD rilevato al momento.'
        }
        
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Errore nella predizione: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/questions', methods=['GET'])
def get_questions():
    """Restituisce le domande del Q-Chat-10"""
    questions = {
        'A1': "Il bambino ti guarda quando lo chiami per nome?",
        'A2': "Quanto è facile per te stabilire un contatto visivo con il bambino?",
        'A3': "Il bambino indica per mostrare che vuole qualcosa? (es. un giocattolo fuori portata)",
        'A4': "Il bambino indica per condividere interesse con te? (es. indicare qualcosa di interessante)",
        'A5': "Il bambino fa finta di giocare? (es. prendersi cura delle bambole, parlare al telefono giocattolo)",
        'A6': "Il bambino segue dove stai guardando?",
        'A7': "Se tu o qualcun altro in famiglia è visibilmente turbato, il bambino mostra segni di voler confortare? (es. accarezzare, abbracciare)",
        'A8': "Come descriveresti le prime parole del bambino?",
        'A9': "Il bambino usa gesti semplici? (es. salutare con la mano)",
        'A10': "Il bambino fissa il vuoto senza uno scopo apparente?"
    }
    
    return jsonify({
        'success': True,
        'questions': questions,
        'instructions': {
            'A1-A9': "Se la risposta è 'A volte', 'Raramente' o 'Mai', assegnare 1 punto",
            'A10': "Se la risposta è 'Sempre', 'Di solito' o 'A volte', assegnare 1 punto",
            'scoring': "Se il punteggio totale è maggiore di 3, ci sono potenziali tratti ASD"
        }
    })