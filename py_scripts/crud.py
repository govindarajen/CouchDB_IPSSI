from typing import Dict, List, Optional, Any, Union
from datetime import datetime
import json
from py_scripts.couchdb_manager import couchdb_manager

class CouchDBCRUD:
    """Gestionnaire des opérations CRUD pour CouchDB"""
    
    def __init__(self):
        """Initialise avec le gestionnaire CouchDB"""
        self.manager = couchdb_manager
        self.db = self.manager.get_database()
    

    def delete_duplicates(self, key_field: str) -> Dict:
        try:
            all_docs = self.get_all_documents()
            seen_keys = set()
            duplicates = []
            
            for doc in all_docs:
                key_value = doc.get(key_field)
                if key_value in seen_keys:
                    duplicates.append(doc['_id'])
                else:
                    seen_keys.add(key_value)
            
            if duplicates:
                result = self.bulk_delete(duplicates)
                return {
                    'success': True,
                    'deleted_count': len(duplicates),
                    'details': result
                }
            else:
                return {
                    'success': True,
                    'deleted_count': 0,
                    'message': 'No duplicates found'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': 'Error during duplicate deletion'
            }
    
    def create_document(self, data: Dict, doc_id: str = None) -> Dict:
        """Crée un nouveau document"""
        try:
            # Ajouter metadata
            document = self.manager.add_timestamp_to_doc(data.copy())
            
            if doc_id:
                document['_id'] = doc_id
            
            # Sauvegarder le document
            doc_id, doc_rev = self.db.save(document)
            
            result = {
                'success': True,
                'id': doc_id,
                'rev': doc_rev,
                'message': 'Document créé avec succès'
            }
            
            print(f"Document créé: {doc_id}")
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'message': 'Erreur lors de la création du document'
            }
            print(f"Erreur création document: {e}")
            return error_result
    
    def multi_create(self, documents: List[Dict]) -> Dict:
        """Crée plusieurs documents en une fois"""
        try:
            # Ajouter timestamps à tous les documents
            processed_docs = []
            for doc in documents:
                processed_doc = self.manager.add_timestamp_to_doc(doc.copy())
                processed_docs.append(processed_doc)
            
            # Insertion en lot
            results = self.db.update(processed_docs)
            
            success_count = sum(1 for result in results if result[0])
            total_count = len(documents)
            
            result = {
                'success': True,
                'total_documents': total_count,
                'successful_inserts': success_count,
                'failed_inserts': total_count - success_count,
                'results': results
            }
            
            print(f"Insertion en lot: {success_count}/{total_count} documents")
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'message': 'Erreur lors de l\'insertion en lot'
            }
            print(f"Erreur insertion en lot: {e}")
            return error_result
    
    # READ Operations
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Récupère un document par son ID"""
        try:
            if doc_id in self.db:
                document = dict(self.db[doc_id])
                print(f"Document récupéré: {doc_id}")
                return document
            else:
                print(f"Document non trouvé: {doc_id}")
                return None
                
        except Exception as e:
            print(f"Erreur lecture document {doc_id}: {e}")
            return None
    
    def get_all_documents(self, include_docs: bool = True, limit: int = None) -> List[Dict]:
        """Récupère tous les documents"""
        try:
            documents = []
            view_params = {'include_docs': include_docs}
            
            if limit:
                view_params['limit'] = limit
            
            for row in self.db.view('_all_docs', **view_params):
                if include_docs and row.doc:
                    # Filtrer les documents système (design documents)
                    if not row.doc.get('_id', '').startswith('_design/'):
                        documents.append(dict(row.doc))
                elif not include_docs:
                    documents.append({
                        'id': row.id,
                        'key': row.key,
                        'value': row.value
                    })
            
            print(f"{len(documents)} documents récupérés")
            return documents
            
        except Exception as e:
            print(f"Erreur lecture tous documents: {e}")
            return []
    
    def update_document(self, doc_id: str, updates: Dict) -> Dict:
        """Met à jour un document"""
        try:
            if doc_id not in self.db:
                return {
                    'success': False,
                    'message': f'Document {doc_id} non trouvé'
                }
            
            # Récupérer le document existant
            document = dict(self.db[doc_id])
            
            # Appliquer les modifications
            for key, value in updates.items():
                if key not in ['_id', '_rev']:  # Ne pas modifier les champs système
                    document[key] = value
            
            # Mettre à jour le timestamp
            document['updated_at'] = datetime.now().isoformat()
            
            # Sauvegarder
            doc_id, doc_rev = self.db.save(document)
            
            result = {
                'success': True,
                'id': doc_id,
                'rev': doc_rev,
                'message': 'Document mis à jour avec succès'
            }
            
            print(f"Document mis à jour: {doc_id}")
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'message': f'Erreur lors de la mise à jour du document {doc_id}'
            }
            print(f"Erreur mise à jour document {doc_id}: {e}")
            return error_result
    
    
    def delete_document(self, doc_id: str) -> Dict:
        """Supprime un document"""
        try:
            if doc_id not in self.db:
                return {
                    'success': False,
                    'message': f'Document {doc_id} non trouvé'
                }
            
            document = self.db[doc_id]
            self.db.delete(document)
            
            result = {
                'success': True,
                'id': doc_id,
                'message': 'Document supprimé avec succès'
            }
            
            print(f"Document supprimé: {doc_id}")
            return result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'message': f'Erreur lors de la suppression du document {doc_id}'
            }
            print(f"Erreur suppression document {doc_id}: {e}")
            return error_result
    
    def count_documents(self, doc_type: str = None) -> int:
        """Compte le nombre de documents"""
        try:
            if doc_type:
                documents = self.get_documents_by_type(doc_type, limit=10000)
                return len(documents)
            else:
                # Compter tous les documents non-système
                all_docs = self.get_all_documents(include_docs=False)
                return len([doc for doc in all_docs if not doc['id'].startswith('_design/')])
                
        except Exception as e:
            print(f"Erreur comptage documents: {e}")
            return 0

# Instance globale
crud_operations = CouchDBCRUD()
