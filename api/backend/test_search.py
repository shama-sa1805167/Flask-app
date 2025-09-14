#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json

# Add the backend directory to the path
sys.path.append(os.path.dirname(__file__))

from app import IslamicSearchEngine

def test_search():
    """Test the search functionality with sample queries."""
    
    print("Testing Islamic Search Engine...")
    
    # Create search engine instance
    search_engine = IslamicSearchEngine()
    
    # Load documents
    try:
        data_path = os.path.join('..', 'scarp', 'combined_dataset.json')
        with open(data_path, 'r', encoding='utf-8') as file:
            documents = json.load(file)
        print(f"Loaded {len(documents)} documents")
    except Exception as e:
        print(f"Error loading documents: {e}")
        return
    
    search_engine.load_documents(documents)
    
    # Test queries
    test_queries = [
        "الله",
        "الصلاة", 
        "القرآن",
        "محمد",
        "الإسلام",
        "prayer",
        "توهم تناقض",
        "مريم"
    ]
    
    print("\n" + "="*50)
    print("TESTING SEARCH QUERIES")
    print("="*50)
    
    for query in test_queries:
        print(f"\nQuery: '{query}'")
        results = search_engine.search(query, num_results=3)
        
        if results:
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                score = result.get('score', 0)
                main_q = result.get('main question', '')[:100] + '...' if len(result.get('main question', '')) > 100 else result.get('main question', '')
                print(f"  {i}. Score: {score:.2f}")
                print(f"     Question: {main_q}")
                print(f"     Source: {result.get('source', 'Unknown')}")
                print()
        else:
            print("No results found")
        
        print("-" * 30)

if __name__ == '__main__':
    test_search()
