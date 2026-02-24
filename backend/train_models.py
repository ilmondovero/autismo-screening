#!/usr/bin/env python3
"""Script per addestrare i modelli e salvare i risultati"""

import os
import sys

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.models.data_processor import DataProcessor
from backend.models.model_trainer import ModelTrainer
from backend.utils.logger import setup_logger


def main():
    logger = setup_logger()
    logger.info("Inizio processo di training...")

    processor = DataProcessor()
    processor.load_datasets()

    X, y = processor.prepare_features()
    X_train, X_test, y_train, y_test = processor.split_data(X, y)

    trainer = ModelTrainer()
    results = trainer.train_all_models(X_train, y_train, X_test, y_test)
    print(results)

    processor.save_processor()
    trainer.save_models()

    logger.info("Training completato con successo!")


if __name__ == "__main__":
    main()