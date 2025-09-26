import couchdb
import requests
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from config.couchdb_config import CouchDBConfig

class CouchDBManager:
    """Gestionnaire principal pour CouchDB"""
    
    def __init__(self):
        """Initialise la connexion à CouchDB"""
        self.config = CouchDBConfig()
        self.server = None
        self.database = None
        self.connect()
    
    def connect(self):
        """Établit la connexion avec CouchDB"""
        try:
            connection_url = self.config.get_connection_url()
            self.server = couchdb.Server(connection_url)
            print(f"Connexion établie avec CouchDB sur {connection_url}")
            
            # Test de la connexion
            info = self.server.version()
            print(f"Version CouchDB: {info}")
            
        except Exception as e:
            print(f"Erreur de connexion à CouchDB: {e}")
            raise
    
    def create_database(self, db_name: str = None) -> bool:
        """Crée une base de données si elle n'existe pas"""
        if db_name is None:
            db_name = self.config.DATABASE
            
        try:
            if db_name in self.server:
                print(f"Base de données '{db_name}' existe déjà")
                self.database = self.server[db_name]
            else:
                self.database = self.server.create(db_name)
                print(f"Base de données '{db_name}' créée avec succès")
            
            return True
            
        except Exception as e:
            print(f"Erreur lors de la création de la base '{db_name}': {e}")
            return False
    
    def get_database(self, db_name: str = None):
        """Récupère une base de données existante"""
        if db_name is None:
            db_name = self.config.DATABASE
            
        try:
            if db_name not in self.server:
                self.create_database(db_name)
            
            self.database = self.server[db_name]
            return self.database
            
        except Exception as e:
            print(f"Erreur lors de l'accès à la base '{db_name}': {e}")
            return None
    
    def list_databases(self) -> List[str]:
        """Liste toutes les bases de données"""
        try:
            return list(self.server)
        except Exception as e:
            print(f"Erreur lors de la liste des bases: {e}")
            return []
    
    def database_info(self, db_name: str = None) -> Dict:
        """Informations sur une base de données"""
        if db_name is None:
            db_name = self.config.DATABASE
            
        try:
            db = self.server[db_name]
            return {
                'name': db_name,
                'doc_count': len(db),
                'doc_del_count': db.info().get('doc_del_count', 0),
                'update_seq': db.info().get('update_seq', 0),
                'disk_size': db.info().get('disk_size', 0),
                'data_size': db.info().get('data_size', 0)
            }
        except Exception as e:
            print(f"Erreur lors de la récupération d'infos sur '{db_name}': {e}")
            return {}
    
    def create_design_document(self, design_name: str, views: Dict) -> bool:
        """Crée un document de design pour les vues MapReduce"""
        try:
            design_doc = {
                '_id': f'_design/{design_name}',
                'views': views
            }
            
            # Vérifier si le document existe déjà
            doc_id = design_doc['_id']
            if doc_id in self.database:
                existing_doc = self.database[doc_id]
                design_doc['_rev'] = existing_doc['_rev']
            
            self.database.save(design_doc)
            print(f"Document de design '{design_name}' créé/mis à jour")
            return True
            
        except Exception as e:
            print(f"Erreur lors de la création du document de design: {e}")
            return False
    
    def create_indexes(self) -> bool:
        """Crée les index nécessaires pour optimiser les performances"""
        indexes = [
            {
                'index': {'fields': ['timestamp']},
                'name': 'timestamp-index',
                'type': 'json'
            },
            {
                'index': {'fields': ['type']},
                'name': 'type-index',
                'type': 'json'
            },
            {
                'index': {'fields': ['created_at']},
                'name': 'created-at-index',
                'type': 'json'
            }
        ]
        
        success_count = 0
        for index in indexes:
            try:
                response = requests.post(
                    f"{self.config.get_database_url()}/_index",
                    json=index,
                    auth=(self.config.USER, self.config.PASSWORD),
                    headers={'Content-Type': 'application/json'}
                )
                
                if response.status_code in [200, 201]:
                    print(f"Index '{index['name']}' créé")
                    success_count += 1
                else:
                    print(f"Problème avec l'index '{index['name']}': {response.text}")
                    
            except Exception as e:
                print(f"Erreur lors de la création de l'index '{index['name']}': {e}")
        
        return success_count == len(indexes)
    
    def add_timestamp_to_doc(self, doc: Dict) -> Dict:
        """Ajoute un timestamp à un document"""
        doc['created_at'] = datetime.now().isoformat()
        doc['updated_at'] = datetime.now().isoformat()
        return doc
    
    def health_check(self) -> Dict:
        """Vérifie l'état de santé de CouchDB"""
        try:
            # Test connexion serveur
            server_info = dict(self.server.version())
            
            # Test base de données
            if self.database:
                db_info = self.database_info()
            else:
                db_info = {}
            
            return {
                'status': 'healthy',
                'server_info': server_info,
                'database_info': db_info,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def close_connection(self):
        """Ferme la connexion (cleanup)"""
        # CouchDB ne nécessite pas de fermeture explicite
        print("Connexion CouchDB fermée")

# Instance globale pour réutilisation
couchdb_manager = CouchDBManager()
