import os
import pickle
import json
import argparse
from typing import List, Dict, Any, Tuple
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from datetime import datetime
import time

class EmailSemanticSearch:
    def __init__(self, 
                 index_path: str = 'data/email_index.faiss',
                 mapping_path: str = 'data/email_mapping.pkl',
                 metadata_path: str = 'data/emails_embedded_metadata.json',
                 model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize the semantic search system for emails.
        
        Args:
            index_path: Path to the FAISS index file
            mapping_path: Path to the email ID mapping file
            metadata_path: Path to the email metadata file
            model_name: Name of the sentence transformer model
        """
        self.index_path = index_path
        self.mapping_path = mapping_path
        self.metadata_path = metadata_path
        self.model_name = model_name
        
        # Load components
        self._load_model()
        self._load_index()
        self._load_mapping()
        self._load_metadata()
        
    def _load_model(self):
        """Load the sentence transformer model."""
        print(f"Loading embedding model: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        print("Model loaded successfully!")
        
    def _load_index(self):
        """Load the FAISS index."""
        if not os.path.exists(self.index_path):
            raise FileNotFoundError(f"FAISS index not found at {self.index_path}")
        
        print(f"Loading FAISS index from {self.index_path}")
        self.index = faiss.read_index(self.index_path)
        print(f"Index loaded with {self.index.ntotal} vectors")
        
    def _load_mapping(self):
        """Load the email ID mapping."""
        if not os.path.exists(self.mapping_path):
            raise FileNotFoundError(f"Mapping file not found at {self.mapping_path}")
            
        print(f"Loading email mapping from {self.mapping_path}")
        with open(self.mapping_path, 'rb') as f:
            self.mapping = pickle.load(f)
        print(f"Loaded mapping for {len(self.mapping)} emails")
        
    def _load_metadata(self):
        """Load the email metadata."""
        if not os.path.exists(self.metadata_path):
            raise FileNotFoundError(f"Metadata file not found at {self.metadata_path}")
            
        print(f"Loading email metadata from {self.metadata_path}")
        with open(self.metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
        print(f"Loaded metadata for {len(self.metadata)} emails")
        
    def search(self, query: str, top_k: int = 10, threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Perform semantic search on emails.
        
        Args:
            query: Search query string
            top_k: Number of top results to return
            threshold: Minimum similarity score threshold
            
        Returns:
            List of dictionaries containing search results
        """
        # Encode the query
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # Search the index
        start_time = time.time()
        distances, indices = self.index.search(query_embedding, min(top_k * 2, self.index.ntotal))
        search_time = time.time() - start_time
        
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if i >= top_k:
                break
                
            # Convert distance to similarity score (1 - normalized distance)
            similarity = 1 - (distance / np.max(distances[0]))
            
            if similarity < threshold:
                continue
                
            # Get email metadata
            email_id = self.mapping[idx]
            email_data = self.metadata[idx]
            
            result = {
                'rank': i + 1,
                'email_id': email_id,
                'similarity_score': similarity,
                'distance': distance,
                'subject': email_data.get('subject', ''),
                'sender': email_data.get('sender', ''),
                'recipient': email_data.get('recipient', ''),
                'date': email_data.get('date', ''),
                'body_preview': email_data.get('body', '')[:200] + '...' if len(email_data.get('body', '')) > 200 else email_data.get('body', ''),
                'full_body': email_data.get('body', ''),
                'message_id': email_data.get('message_id', ''),
                'search_time_ms': search_time * 1000
            }
            results.append(result)
            
        return results
    
    def search_by_date_range(self, query: str, start_date: str = None, end_date: str = None, 
                           top_k: int = 10, threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Perform semantic search with date filtering.
        
        Args:
            query: Search query string
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            top_k: Number of top results to return
            threshold: Minimum similarity score threshold
            
        Returns:
            List of dictionaries containing search results
        """
        # First get all results
        all_results = self.search(query, top_k * 3, threshold)
        
        # Filter by date if specified
        if start_date or end_date:
            filtered_results = []
            for result in all_results:
                email_date = result.get('date', '')
                if not email_date:
                    continue
                    
                try:
                    # Parse email date (assuming ISO format or similar)
                    if 'T' in email_date:
                        email_date = email_date.split('T')[0]
                    
                    if start_date and email_date < start_date:
                        continue
                    if end_date and email_date > end_date:
                        continue
                        
                    filtered_results.append(result)
                except:
                    continue
                    
            return filtered_results[:top_k]
        
        return all_results[:top_k]
    
    def search_by_sender(self, query: str, sender: str = None, top_k: int = 10, 
                        threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Perform semantic search with sender filtering.
        
        Args:
            query: Search query string
            sender: Sender email address to filter by
            top_k: Number of top results to return
            threshold: Minimum similarity score threshold
            
        Returns:
            List of dictionaries containing search results
        """
        # First get all results
        all_results = self.search(query, top_k * 3, threshold)
        
        # Filter by sender if specified
        if sender:
            filtered_results = []
            sender_lower = sender.lower()
            for result in all_results:
                result_sender = result.get('sender', '').lower()
                if sender_lower in result_sender:
                    filtered_results.append(result)
            return filtered_results[:top_k]
        
        return all_results[:top_k]
    
    def get_email_by_id(self, email_id: str) -> Dict[str, Any]:
        """
        Get full email details by ID.
        
        Args:
            email_id: Email message ID
            
        Returns:
            Email data dictionary
        """
        for i, email in enumerate(self.metadata):
            if email.get('message_id') == email_id:
                return {
                    'email_id': email_id,
                    'subject': email.get('subject', ''),
                    'sender': email.get('sender', ''),
                    'recipient': email.get('recipient', ''),
                    'date': email.get('date', ''),
                    'body': email.get('body', ''),
                    'message_id': email.get('message_id', ''),
                    'index_position': i
                }
        return None

def print_results(results: List[Dict[str, Any]], query: str):
    """Pretty print search results."""
    print(f"\n{'='*80}")
    print(f"SEMANTIC SEARCH RESULTS")
    print(f"Query: '{query}'")
    print(f"Found {len(results)} results")
    print(f"{'='*80}\n")
    
    for i, result in enumerate(results):
        print(f"Rank {result['rank']} (Score: {result['similarity_score']:.3f})")
        print(f"Subject: {result['subject']}")
        print(f"From: {result['sender']}")
        print(f"Date: {result['date']}")
        print(f"Preview: {result['body_preview']}")
        print(f"Email ID: {result['email_id']}")
        print(f"Search time: {result['search_time_ms']:.2f}ms")
        print("-" * 80)

def main():
    parser = argparse.ArgumentParser(description='Semantic Email Search')
    parser.add_argument('query', help='Search query')
    parser.add_argument('--top-k', type=int, default=10, help='Number of results to return')
    parser.add_argument('--threshold', type=float, default=0.0, help='Minimum similarity threshold')
    parser.add_argument('--sender', help='Filter by sender email')
    parser.add_argument('--start-date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='End date (YYYY-MM-DD)')
    parser.add_argument('--interactive', action='store_true', help='Run in interactive mode')
    
    args = parser.parse_args()
    
    try:
        # Initialize search system
        search_system = EmailSemanticSearch()
        
        if args.interactive:
            print("Email Semantic Search - Interactive Mode")
            print("Type 'quit' to exit")
            print("-" * 50)
            
            while True:
                query = input("\nEnter search query: ").strip()
                if query.lower() == 'quit':
                    break
                    
                if not query:
                    continue
                    
                # Get search parameters
                try:
                    top_k = int(input("Number of results (default 10): ") or "10")
                except ValueError:
                    top_k = 10
                    
                try:
                    threshold = float(input("Similarity threshold (default 0.0): ") or "0.0")
                except ValueError:
                    threshold = 0.0
                    
                sender = input("Filter by sender (optional): ").strip() or None
                start_date = input("Start date YYYY-MM-DD (optional): ").strip() or None
                end_date = input("End date YYYY-MM-DD (optional): ").strip() or None
                
                # Perform search
                if sender or start_date or end_date:
                    results = search_system.search_by_date_range(
                        query, start_date, end_date, top_k, threshold
                    )
                    if sender:
                        results = search_system.search_by_sender(query, sender, top_k, threshold)
                else:
                    results = search_system.search(query, top_k, threshold)
                
                print_results(results, query)
                
        else:
            # Single search
            if args.sender or args.start_date or args.end_date:
                results = search_system.search_by_date_range(
                    args.query, args.start_date, args.end_date, args.top_k, args.threshold
                )
                if args.sender:
                    results = search_system.search_by_sender(args.query, args.sender, args.top_k, args.threshold)
            else:
                results = search_system.search(args.query, args.top_k, args.threshold)
            
            print_results(results, args.query)
            
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
