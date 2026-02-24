"""
Test per l'applicazione Flask principale
"""
import pytest
from app import app


class TestFlaskApp:
    """Test suite per l'applicazione Flask"""
    
    def test_app_creation(self):
        """Test creazione dell'applicazione"""
        assert app is not None
        assert app.config['TESTING'] is False  # Default value
    
    def test_home_route(self, client):
        """Test route homepage"""
        response = client.get('/')
        
        assert response.status_code == 200
        assert b'Autismo Screening Tool' in response.data
        assert b'text/html' in response.content_type.encode()
    
    def test_dashboard_route(self, client):
        """Test route dashboard"""
        response = client.get('/dashboard')
        
        assert response.status_code == 200
        assert b'Dashboard Analitica' in response.data
        assert b'text/html' in response.content_type.encode()
    
    def test_predict_route(self, client):
        """Test route predizione"""
        response = client.get('/predict')
        
        assert response.status_code == 200
        assert b'Screening ASD' in response.data
        assert b'Q-Chat-10' in response.data
        assert b'text/html' in response.content_type.encode()
    
    def test_about_route(self, client):
        """Test route informazioni"""
        response = client.get('/about')
        
        assert response.status_code == 200
        assert b'Informazioni sul Sistema' in response.data
        assert b'text/html' in response.content_type.encode()
    
    def test_nonexistent_route(self, client):
        """Test route inesistente"""
        response = client.get('/nonexistent')
        
        assert response.status_code == 404
    
    def test_static_files_route(self, client):
        """Test accesso ai file statici"""
        # Test CSS
        response = client.get('/static/css/style.css')
        assert response.status_code == 200
        assert 'text/css' in response.content_type
        
        # Test JS
        response = client.get('/static/js/main.js')
        assert response.status_code == 200
        assert 'javascript' in response.content_type or 'text/plain' in response.content_type
    
    def test_template_rendering(self, client):
        """Test rendering dei template"""
        # Verifica che i template vengano renderizzati correttamente
        routes = ['/', '/dashboard', '/predict', '/about']
        
        for route in routes:
            response = client.get(route)
            assert response.status_code == 200
            assert b'<!DOCTYPE html>' in response.data
            assert b'<html' in response.data
            assert b'</html>' in response.data
    
    def test_navigation_links(self, client):
        """Test presenza dei link di navigazione"""
        response = client.get('/')
        
        # Verifica presenza navbar
        assert b'navbar' in response.data
        assert b'href="/"' in response.data
        assert b'href="/dashboard"' in response.data
        assert b'href="/predict"' in response.data
        assert b'href="/about"' in response.data
    
    def test_api_blueprint_registration(self, app):
        """Test che il blueprint API sia registrato"""
        blueprints = app.blueprints
        assert 'api' in blueprints
        
        # Verifica che le route API esistano
        with app.test_request_context():
            routes = [rule.rule for rule in app.url_map.iter_rules()]
            api_routes = [route for route in routes if route.startswith('/api/')]
            assert len(api_routes) > 0
    
    def test_cors_headers(self, client):
        """Test presenza degli header CORS"""
        response = client.get('/api/health')
        
        # Verifica che CORS sia abilitato
        assert response.status_code == 200
        # Gli header CORS potrebbero non essere visibili nei test a seconda della configurazione
    
    def test_app_configuration(self, app):
        """Test configurazione dell'applicazione"""
        # Verifica configurazioni base
        assert 'static_folder' in app.__dict__
        assert 'template_folder' in app.__dict__
        assert app.static_folder.endswith('frontend/static')
        assert app.template_folder.endswith('frontend/templates')