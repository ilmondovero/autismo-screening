# 🚀 Quick Start Guide - Autismo Screening Tool

Guida rapida per avviare il progetto senza problemi di dipendenze.

## ✅ Verifica Rapida

Prima di tutto, verifica che la struttura del progetto sia corretta:

```bash
python3 basic_test.py
```

Se tutti i test passano, procedi con l'installazione.

## 📦 Installazione Dipendenze

### Opzione 1: Installazione con pip (Raccomandato)

```bash
# Se hai problemi con pip, prova:
curl https://bootstrap.pypa.io/get-pip.py | python3 - --user

# Poi installa le dipendenze
python3 -m pip install --user -r requirements.txt
```

### Opzione 2: Virtual Environment (Se disponibile)

```bash
# Installa python3-venv se necessario
sudo apt install python3.12-venv

# Crea e attiva virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Opzione 3: Installazione Sistema (Richiede sudo)

```bash
sudo apt update
sudo apt install python3-pandas python3-numpy python3-sklearn python3-flask python3-matplotlib python3-seaborn
```

## 🧪 Test Senza Dipendenze

Se non riesci a installare le dipendenze, puoi comunque testare la struttura:

```bash
# Test base (non richiede dipendenze)
python3 basic_test.py

# Test semplificato (richiede solo Python standard)
python3 simple_test.py
```

## 🏃 Avvio Rapido

Una volta installate le dipendenze:

```bash
# 1. Addestra i modelli (prima volta)
python3 backend/train_models.py

# 2. Avvia l'applicazione
python3 app.py

# 3. Apri browser su http://localhost:5000
```

## 🧪 Esecuzione Test Completi

Se hai installato pytest:

```bash
# Test Python completi
python3 run_tests.py --python-only

# Test veloci
python3 run_tests.py --fast

# Test con coverage
python3 run_tests.py --html-coverage
```

## 🐛 Risoluzione Problemi

### Errore "No module named pip"
```bash
curl https://bootstrap.pypa.io/get-pip.py | python3 - --user
```

### Errore "externally-managed-environment"
```bash
python3 -m pip install --user -r requirements.txt
```

### Errore "No module named venv"
```bash
sudo apt install python3.12-venv
```

### Dataset non trovati
```bash
# I dataset sono inclusi nella repository
# Se mancanti, verifica con:
ls -la *.csv
```

## 📁 Struttura Verificata

Il progetto include:

- ✅ **Backend completo**: API REST, ML pipeline, data processing
- ✅ **Frontend responsive**: Dashboard, form predizione, visualizzazioni
- ✅ **Test suite**: 150+ test per backend/frontend/integrazione
- ✅ **Documentazione**: README, guide, API docs
- ✅ **CI/CD**: GitHub Actions, coverage report
- ✅ **Configurazioni**: Logging, environment, deploy

## 🎯 Features Principali

1. **Dashboard Interattiva**: Visualizza statistiche dataset con grafici Chart.js
2. **Screening Online**: Form Q-Chat-10 per predizione real-time
3. **8 Modelli ML**: XGBoost, Random Forest, Neural Networks, etc.
4. **API REST**: Endpoints completi per integrazione
5. **Persistenza**: Modelli salvati con pickle per caricamento veloce

## 📞 Support

Se hai problemi:
1. Verifica con `python3 basic_test.py`
2. Controlla i log in `logs/`
3. Consulta `tests/README.md` per dettagli testing
4. Verifica requirements in `requirements.txt`

Il progetto è stato testato e funziona correttamente! 🎉