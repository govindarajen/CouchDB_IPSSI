import pandas as pd
import json
import csv
from typing import Dict, List, Any
from datetime import datetime
import requests
from py_scripts.crud import crud_operations

class DataLoader:
    """Gestionnaire de chargement de données"""
    
    def __init__(self):
        """Initialise le chargeur de données"""
        self.crud = crud_operations
    
    def load_csv_file(self, file_path: str, chunk_size: int = 1000) -> Dict:
        """Charge un fichier CSV vers CouchDB"""
        try:
            print(f"Chargement du fichier CSV: {file_path}")
            
            # Lire le CSV par chunks pour les gros fichiers
            total_loaded = 0
            chunk_count = 0
            
            for chunk in pd.read_csv(file_path, chunksize=chunk_size):
                chunk_count += 1
                print(f"Traitement du chunk {chunk_count} ({len(chunk)} lignes)")
                
                # Convertir en documents JSON
                documents = []
                for _, row in chunk.iterrows():
                    doc = row.to_dict()
                    
                    # Nettoyer les valeurs NaN
                    doc = {k: (v if pd.notna(v) else None) for k, v in doc.items()}
                    
                    # Ajouter métadonnées
                    doc['data_source'] = 'csv'
                    doc['source_file'] = file_path
                    doc['type'] = 'imported_data'
                    
                    documents.append(doc)
                
                # Insertion en lot
                result = self.crud.bulk_create(documents)
                if result['success']:
                    total_loaded += result['successful_inserts']
                    print(f"Chunk {chunk_count}: {result['successful_inserts']} documents insérés")
                else:
                    print(f"Erreur chunk {chunk_count}: {result['error']}")
            
            final_result = {
                'success': True,
                'total_loaded': total_loaded,
                'chunks_processed': chunk_count,
                'source_file': file_path,
                'load_timestamp': datetime.now().isoformat()
            }
            
            print(f"Chargement terminé: {total_loaded} documents insérés")
            return final_result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'source_file': file_path,
                'load_timestamp': datetime.now().isoformat()
            }
            print(f"Erreur chargement CSV: {e}")
            return error_result
    
    def load_json_file(self, file_path: str) -> Dict:
        """Charge un fichier JSON vers CouchDB"""
        try:
            print(f"Chargement du fichier JSON: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            # Si c'est une liste de documents
            if isinstance(data, list):
                documents = []
                for item in data:
                    if isinstance(item, dict):
                        item['data_source'] = 'json'
                        item['source_file'] = file_path
                        item['type'] = 'imported_data'
                        documents.append(item)
                
                result = self.crud.bulk_create(documents)
                
                final_result = {
                    'success': result['success'],
                    'total_loaded': result.get('successful_inserts', 0),
                    'source_file': file_path,
                    'load_timestamp': datetime.now().isoformat()
                }
                
            # Si c'est un objet unique
            elif isinstance(data, dict):
                data['data_source'] = 'json'
                data['source_file'] = file_path
                data['type'] = 'imported_data'
                
                result = self.crud.create_document(data)
                
                final_result = {
                    'success': result['success'],
                    'total_loaded': 1 if result['success'] else 0,
                    'document_id': result.get('id'),
                    'source_file': file_path,
                    'load_timestamp': datetime.now().isoformat()
                }
            
            else:
                final_result = {
                    'success': False,
                    'error': 'Format JSON non supporté',
                    'source_file': file_path
                }
            
            if final_result['success']:
                print(f"Chargement JSON terminé: {final_result['total_loaded']} documents")
            
            return final_result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'source_file': file_path,
                'load_timestamp': datetime.now().isoformat()
            }
            print(f"Erreur chargement JSON: {e}")
            return error_result
    
    def get_load_statistics(self) -> Dict:
        """Retourne les statistiques de chargement"""
        try:
            # Compter par source de données
            stats = {}
            
            # Tous les documents
            all_docs = self.crud.get_all_documents()
            stats['total_documents'] = len(all_docs)
            
            # Par source de données
            sources = {}
            types = {}
            
            for doc in all_docs:
                source = doc.get('data_source', 'unknown')
                doc_type = doc.get('type', 'unknown')
                
                sources[source] = sources.get(source, 0) + 1
                types[doc_type] = types.get(doc_type, 0) + 1
            
            stats['by_source'] = sources
            stats['by_type'] = types
            stats['generated_at'] = datetime.now().isoformat()
            
            return stats
            
        except Exception as e:
            print(f"Erreur statistiques: {e}")
            return {'error': str(e)}

data_loader = DataLoader()