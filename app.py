import os

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from flask import Flask, render_template
from flask_cors import CORS
from backend.api.routes import api_bp, init_models
from backend.utils.logger import setup_logger

# Setup logging
logger = setup_logger()


def create_app():
    """Application factory pattern"""
    app = Flask(__name__,
                static_folder='frontend/static',
                template_folder='frontend/templates')

    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')

    CORS(app)
    app.register_blueprint(api_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')

    @app.route('/predict')
    def predict_page():
        return render_template('predict.html')

    @app.route('/about')
    def about():
        return render_template('about.html')

    with app.app_context():
        init_models()

    return app


app = create_app()

if __name__ == '__main__':
    logger.info("Avvio dell'applicazione Autismo...")
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=debug, host='0.0.0.0', port=port, use_reloader=False)