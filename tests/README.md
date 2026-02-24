# Test Suite Documentation

Suite di test completa per l'Autismo Screening Tool con copertura di backend, frontend e integrazione.

## Struttura Test

```
tests/
├── conftest.py              # Configurazioni pytest e fixtures globali
├── test_app.py              # Test applicazione Flask principale
├── test_data_processor.py   # Test data processing e ML pipeline
├── test_model_trainer.py    # Test training e predizione modelli
├── test_api_routes.py       # Test API REST endpoints
├── test_utils.py            # Test utilities e logging
├── integration/             # Test di integrazione
│   └── test_full_pipeline.py
└── frontend/                # Test JavaScript
    ├── test_frontend.js
    ├── package.json
    └── jest.setup.js
```

## Esecuzione Test

### Test Python (Backend)

```bash
# Tutti i test
pytest

# Con coverage
pytest --cov=backend --cov=app --cov-report=html

# Test specifici
pytest tests/test_data_processor.py -v
pytest -m "not slow"  # Solo test veloci
pytest -m "integration"  # Solo test integrazione
```

### Test JavaScript (Frontend)

```bash
cd tests/frontend
npm install
npm test
npm run test:coverage
```

### Script Unificato

```bash
# Tutti i test con report
python run_tests.py

# Solo backend
python run_tests.py --python-only

# Solo frontend
python run_tests.py --frontend-only

# Con coverage HTML
python run_tests.py --html-coverage

# Test veloci
python run_tests.py --fast
```

## Copertura Test

### Backend (Python)
- **DataProcessor**: 95%+ coverage
  - Caricamento e preprocessing dataset
  - Standardizzazione valori categorici
  - Feature engineering e encoding
  - Generazione analytics
  - Persistenza con pickle

- **ModelTrainer**: 90%+ coverage
  - Training 8 modelli ML diversi
  - Calcolo metriche performance
  - Selezione modello migliore
  - Predizioni singole
  - Salvataggio/caricamento modelli

- **API Routes**: 85%+ coverage
  - Endpoints REST completi
  - Gestione errori
  - Validazione input
  - Risposte JSON strutturate

- **Flask App**: 90%+ coverage
  - Route pagine web
  - Template rendering
  - Configurazione applicazione

### Frontend (JavaScript)
- **Main.js**: Utilities e funzioni comuni
- **Dashboard.js**: Caricamento dati e grafici
- **Predict.js**: Form predizione e risultati
- **Chart Creation**: Funzioni Chart.js

### Integrazione
- Pipeline completo: Data → Training → Prediction
- API end-to-end workflows
- Consistenza dati tra componenti
- Performance testing

## Fixtures e Mock

### Fixtures Principali
- `sample_data`: Dataset pandas di test (100 record)
- `mock_csv_files`: File CSV temporanei per test
- `data_processor`: Istanza DataProcessor
- `model_trainer`: Istanza ModelTrainer
- `trained_models`: Modelli pre-addestrati per test
- `client`: Flask test client
- `temp_dir`: Directory temporanea per test

### Mock Automatici
- File CSV dataset tramite `mock_file_paths`
- Modelli ML per test veloci
- API responses per test frontend
- Canvas context per Chart.js

## CI/CD Pipeline

GitHub Actions workflow con:
- **Test Matrix**: Python 3.8-3.11
- **Frontend Tests**: Node.js 18
- **Integration Tests**: Pipeline completo
- **Security Scans**: Bandit, Safety
- **Code Quality**: Flake8, Black, MyPy
- **Coverage Reports**: Codecov integration

## Configurazioni

### pytest.ini
- Coverage minimo 80%
- Report HTML in `htmlcov/`
- Markers personalizzati (slow, integration, unit)
- Filtri warnings

### .coveragerc
- Esclusioni file test e frontend
- Branch coverage abilitato
- Report dettagliati

### Jest (Frontend)
- Ambiente jsdom
- Mock automatici browser APIs
- Coverage frontend separato

## Best Practices

### Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`
- Markers: `@pytest.mark.slow`, `@pytest.mark.integration`

### Test Organization
- Un file di test per modulo
- Fixtures in `conftest.py`
- Mock vicini ai test che li usano
- Separazione unit/integration tests

### Performance
- Test veloci per sviluppo quotidiano
- Test lenti marcati con `@pytest.mark.slow`
- Mock per dipendenze esterne
- Parallel execution supportato

### Maintenance
- Test automaticamente aggiornati per modifiche future
- Fixtures flessibili per nuove features
- Mock che riflettono API reali
- Coverage report per identificare gap

## Comandi Utili

```bash
# Coverage report dettagliato
coverage report --show-missing

# Test specifico con debug
pytest tests/test_api_routes.py::TestAPIRoutes::test_predict_endpoint_success -v -s

# Profiling test lenti
pytest --durations=10

# Test con breakpoint debugging
pytest --pdb

# Clean coverage data
coverage erase

# Run tests with specific markers
pytest -m "unit and not slow"
```

## Troubleshooting

### Errori Comuni
1. **Import errors**: Verificare PYTHONPATH in conftest.py
2. **File not found**: Controllare mock_csv_files fixture
3. **Model loading**: Verificare trained_models fixture
4. **Frontend tests fail**: Installare npm dependencies

### Debug Tips
- Usare `-v` per output verboso
- Usare `-s` per vedere print statements
- Usare `--pdb` per debugging interattivo
- Verificare log files in `logs/`