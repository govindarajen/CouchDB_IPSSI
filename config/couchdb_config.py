"""
Configuration CouchDB pour le projet
"""

import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

class CouchDBConfig:
    """Configuration pour CouchDB"""
    
    # Configuration de base
    HOST = os.getenv('COUCHDB_HOST', 'localhost')
    PORT = int(os.getenv('COUCHDB_PORT', 5984))
    USER = os.getenv('COUCHDB_USER', 'admin')
    PASSWORD = os.getenv('COUCHDB_PASSWORD', 'password')
    DATABASE = os.getenv('COUCHDB_DATABASE', 'db')
    
    # URL complète (pour cloud)
    URL = os.getenv('COUCHDB_URL')
    API_KEY = os.getenv('COUCHDB_API_KEY')
    
    @classmethod
    def get_connection_url(cls):
        """Retourne l'URL de connexion à CouchDB"""
        if cls.URL:
            return cls.URL
        else:
            return f"http://{cls.USER}:{cls.PASSWORD}@{cls.HOST}:{cls.PORT}"
    
    @classmethod
    def get_database_url(cls):
        """Retourne l'URL complète avec la base de données"""
        return f"{cls.get_connection_url()}/{cls.DATABASE}"

# Configuration pour les différents environnements
ENVIRONMENTS = {
    'development': {
        'debug': True,
        'testing': False
    }
}

# Configuration actuelle
CURRENT_ENV = os.getenv('FLASK_ENV', 'development')
CONFIG = ENVIRONMENTS.get(CURRENT_ENV, ENVIRONMENTS['development'])
