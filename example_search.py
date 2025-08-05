#!/usr/bin/env python3
"""
Example usage of the Email Semantic Search system.

This script demonstrates various ways to use the semantic search functionality.
"""

from search_emails import EmailSemanticSearch, print_results

def example_basic_search():
    """Example of basic semantic search."""
    print("=== Basic Semantic Search Example ===")
    
    search_system = EmailSemanticSearch()
    
    # Example queries
    queries = [
        "meeting schedule",
        "project deadline",
        "budget approval",
        "client presentation",
        "team collaboration"
    ]
    
    for query in queries:
        print(f"\nSearching for: '{query}'")
        results = search_system.search(query, top_k=5, threshold=0.1)
        print_results(results, query)

def example_filtered_search():
    """Example of search with filters."""
    print("\n=== Filtered Search Examples ===")
    
    search_system = EmailSemanticSearch()
    
    # Search with date range
    print("\n1. Search for 'meeting' in specific date range:")
    results = search_system.search_by_date_range(
        query="meeting",
        start_date="2001-01-01",
        end_date="2001-12-31",
        top_k=5,
        threshold=0.1
    )
    print_results(results, "meeting (date filtered)")
    
    # Search with sender filter
    print("\n2. Search for 'project' from specific sender:")
    results = search_system.search_by_sender(
        query="project",
        sender="enron",
        top_k=5,
        threshold=0.1
    )
    print_results(results, "project (sender filtered)")

def example_interactive_demo():
    """Interactive demonstration."""
    print("\n=== Interactive Demo ===")
    print("This will let you try different search queries interactively.")
    
    search_system = EmailSemanticSearch()
    
    while True:
        print("\n" + "="*50)
        print("Email Semantic Search Demo")
        print("="*50)
        print("1. Basic search")
        print("2. Search with date filter")
        print("3. Search with sender filter")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '4':
            print("Goodbye!")
            break
        elif choice == '1':
            query = input("Enter search query: ").strip()
            if query:
                results = search_system.search(query, top_k=5)
                print_results(results, query)
        elif choice == '2':
            query = input("Enter search query: ").strip()
            start_date = input("Enter start date (YYYY-MM-DD): ").strip()
            end_date = input("Enter end date (YYYY-MM-DD): ").strip()
            if query:
                results = search_system.search_by_date_range(
                    query, start_date or None, end_date or None, top_k=5
                )
                print_results(results, query)
        elif choice == '3':
            query = input("Enter search query: ").strip()
            sender = input("Enter sender email: ").strip()
            if query:
                results = search_system.search_by_sender(query, sender, top_k=5)
                print_results(results, query)
        else:
            print("Invalid choice. Please try again.")

def example_advanced_queries():
    """Example of more advanced semantic queries."""
    print("\n=== Advanced Query Examples ===")
    
    search_system = EmailSemanticSearch()
    
    # More complex semantic queries
    advanced_queries = [
        "quarterly financial report",
        "employee performance review",
        "contract negotiation",
        "system maintenance schedule",
        "emergency response protocol",
        "compliance requirements",
        "strategic planning session",
        "customer feedback analysis"
    ]
    
    for query in advanced_queries:
        print(f"\nSearching for: '{query}'")
        results = search_system.search(query, top_k=3, threshold=0.2)
        if results:
            print_results(results, query)
        else:
            print(f"No results found for '{query}' with threshold 0.2")

def main():
    """Run all examples."""
    print("Email Semantic Search - Example Usage")
    print("="*50)
    
    try:
        # Initialize search system
        search_system = EmailSemanticSearch()
        print("Search system initialized successfully!")
        
        # Run examples
        example_basic_search()
        example_filtered_search()
        example_advanced_queries()
        
        # Ask if user wants interactive demo
        response = input("\nWould you like to try interactive demo? (y/n): ").strip().lower()
        if response == 'y':
            example_interactive_demo()
            
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have the required data files in the 'data' directory:")
        print("- email_index.faiss")
        print("- email_mapping.pkl") 
        print("- emails_embedded_metadata.json")

if __name__ == '__main__':
    main() 