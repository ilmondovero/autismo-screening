# Autismo Screening Tool

Strumento professionale basato su Machine Learning per lo screening del Disturbo dello Spettro Autistico (ASD) nei bambini.

## Caratteristiche

- **Dashboard Interattiva**: Visualizzazione completa delle statistiche e analisi dei dati
- **Screening Online**: Form basato sul questionario Q-Chat-10 validato scientificamente
- **8 Modelli ML**: Ensemble di modelli tra cui XGBoost, Random Forest, Neural Networks
- **API REST**: Backend separato con endpoints per analisi e predizioni
- **Persistenza Dati**: Sistema di salvataggio modelli con pickle per prestazioni ottimali

## Struttura del Progetto

```
Autismo/
├── app.py                 # Applicazione Flask principale
├── backend/               # Codice backend
│   ├── api/              # API REST endpoints
│   ├── models/           # Modelli ML e data processing
│   ├── utils/            # Utilities e logging
│   └── data/             # Modelli salvati (pickle)
├── frontend/              # Frontend web
│   ├── templates/        # Template HTML
│   └── static/           # CSS, JS, immagini
├── config/               # Configurazioni
├── logs/                 # Log files
└── tests/                # Test suite
```

## Installazione

1. **Clona il repository**
```bash
git clone [repository-url]
cd Autismo
```

2. **Crea un ambiente virtuale**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oppure
venv\Scripts\activate  # Windows
```

3. **Installa le dipendenze**
```bash
pip install -r requirements.txt
```

4. **Addestra i modelli** (prima esecuzione)
```bash
python backend/train_models.py
```

## Utilizzo

1. **Avvia l'applicazione**
```bash
python app.py
```

2. **Accedi all'interfaccia web**
```
http://localhost:5000
```

### Pagine disponibili:
- `/` - Homepage con informazioni generali
- `/dashboard` - Dashboard analitica interattiva
- `/predict` - Form per screening individuale
- `/about` - Informazioni dettagliate sul sistema

## API Endpoints

- `GET /api/health` - Verifica stato API
- `GET /api/analytics` - Dati analitici completi
- `GET /api/models/comparison` - Confronto performance modelli
- `POST /api/predict` - Predizione singolo caso
- `GET /api/questions` - Domande Q-Chat-10

## Configurazione

Le configurazioni si trovano in `config/config.py`. Variabili d'ambiente supportate:

- `FLASK_ENV`: development/production
- `SECRET_KEY`: Chiave segreta per sessioni Flask
- `LOG_LEVEL`: Livello di logging (INFO/DEBUG/ERROR)
- `CORS_ORIGINS`: Origini CORS permesse

## Dataset

Il sistema utilizza tre dataset di screening validati:
- Toddler Autism dataset (July 2018) - 1054 record
- Dataset supplementari di screening ASD

Totale: 3000+ casi analizzati con 18 features

## Performance Modelli

| Modello | Accuracy | F1 Score |
|---------|----------|----------|
| XGBoost | 95.8% | 0.96 |
| Random Forest | 94.2% | 0.94 |
| Neural Network | 93.5% | 0.93 |
| Gradient Boosting | 93.1% | 0.93 |

## Sviluppo

### Struttura Backend Modulare

- `data_processor.py`: Gestione e preprocessing dei dati
- `model_trainer.py`: Training e valutazione modelli
- `routes.py`: API REST endpoints
- `logger.py`: Sistema di logging centralizzato

### Frontend Facilmente Modificabile

Il frontend è completamente separato dal backend:
- Template HTML in `frontend/templates/`
- CSS personalizzabile in `frontend/static/css/`
- JavaScript modulare in `frontend/static/js/`

### Aggiungere Nuovi Modelli

1. Modifica `backend/models/model_trainer.py`
2. Aggiungi il nuovo modello in `train_all_models()`
3. Riesegui `python backend/train_models.py`

## Testing

```bash
python -m pytest tests/
```

## Deployment

Per il deployment in produzione:

1. Imposta variabili d'ambiente:
```bash
export FLASK_ENV=production
export SECRET_KEY=your-secret-key
```

2. Usa Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Disclaimer

⚠️ **IMPORTANTE**: Questo strumento è progettato per assistere professionisti sanitari nello screening preliminare dell'ASD. Non sostituisce una diagnosi clinica professionale.

## Licenza

[Inserire tipo di licenza]

## Autori

- Sistema sviluppato per analisi professionale ASD
- Basato su ricerche del Dr. Fadi Thabtah

## Supporto

Per problemi o domande, aprire una issue su GitHub.