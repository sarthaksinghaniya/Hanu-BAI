"""
HANU-BAI Python Documentation Demo
A simple demo to showcase the Python documentation search feature
"""
import sys
import os
from typing import Dict, Any
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the PythonDocsSearch class
from modules.python_docs import PythonDocsSearch

class PythonDocsDemo:
    """Demo class for Python documentation search feature"""
    
    def __init__(self):
        """Initialize the demo"""
        self.docs = PythonDocsSearch()
        self.demo_queries = [
            "list comprehension",
            "dictionary methods",
            "decorators",
            "context managers",
            "generators",
            "async/await"
        ]
        self.demo_help_topics = [
            "list",
            "dict",
            "os.path",
            "datetime",
            "json",
            "re"
        ]
    
    def run_demo(self):
        """Run the interactive demo"""
        print("\n" + "="*60)
        print("HANU-BAI Python Documentation Demo".center(60))
        print("="*60 + "\n")
        
        while True:
            print("\n" + "-"*60)
            print("1. Search Python Documentation")
            print("2. Get Help on Python Topic")
            print("3. Run Demo Queries")
            print("4. Exit")
            
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == "1":
                self._search_demo()
            elif choice == "2":
                self._help_demo()
            elif choice == "3":
                self._run_auto_demo()
            elif choice == "4":
                print("\nThank you for trying HANU-BAI Python Documentation Demo!")
                break
            else:
                print("\nInvalid choice. Please try again.")
    
    def _search_demo(self):
        """Demo search functionality"""
        print("\n" + "="*60)
        print("PYTHON DOCUMENTATION SEARCH".center(60))
        print("="*60)
        print("\nExample queries:")
        for i, query in enumerate(self.demo_queries, 1):
            print(f"  {i}. {query}")
        
        query = input("\nEnter your search query (or press Enter to go back): ").strip()
        if not query:
            return
            
        print("\nSearching Python documentation...\n")
        result = self.docs.search_python_docs(query)
        print("\n" + "="*60)
        print("SEARCH RESULTS".center(60))
        print("="*60)
        print(result["response"])
        
        if result.get("source") == "python_docs":
            print("\n" + "-"*60)
            print("Try these related commands in HANU-BAI:")
            print(f"- 'python {query}'")
            print("-'help <topic>' for specific help")
    
    def _help_demo(self):
        """Demo help functionality"""
        print("\n" + "="*60)
        print("PYTHON HELP TOPICS".center(60))
        print("="*60)
        print("\nAvailable help topics:")
        for i, topic in enumerate(self.demo_help_topics, 1):
            print(f"  {i}. {topic}")
        
        topic = input("\nEnter a topic (or press Enter to go back): ").strip()
        if not topic:
            return
            
        print(f"\nGetting help on: {topic}\n")
        help_text = self.docs.get_help_on_topic(topic)
        
        print("\n" + "="*60)
        print(f"PYTHON HELP: {topic.upper()}".center(60))
        print("="*60)
        print(help_text)
    
    def _run_auto_demo(self):
        """Run through demo queries automatically"""
        print("\n" + "="*60)
        print("AUTOMATED DEMO".center(60))
        print("="*60)
        
        # Demo searches
        print("\n" + "-"*60)
        print("DEMO: SEARCHING PYTHON DOCUMENTATION".center(60))
        print("-"*60)
        for query in self.demo_queries[:3]:  # Show first 3 for brevity
            input(f"\nPress Enter to search: '{query}'...")
            print(f"\nSearching for: {query}")
            result = self.docs.search_python_docs(query)
            print("\n" + "-"*40)
            print(result["response"])
            print("-"*40)
        
        # Demo help topics
        print("\n" + "-"*60)
        print("DEMO: GETTING HELP ON PYTHON TOPICS".center(60))
        print("-"*60)
        for topic in self.demo_help_topics[:3]:  # Show first 3 for brevity
            input(f"\nPress Enter to get help on: '{topic}'...")
            print(f"\nGetting help on: {topic}")
            help_text = self.docs.get_help_on_topic(topic)
            print("\n" + "-"*40)
            print(help_text)
            print("-"*40)
        
        print("\n" + "="*60)
        print("DEMO COMPLETE".center(60))
        print("="*60)
        print("\nTry these commands in HANU-BAI:")
        print("- 'python list comprehension'")
        print("- 'help dictionary'")
        print("- 'python_help os.path'")


def main():
    """Main function to run the demo"""
    try:
        demo = PythonDocsDemo()
        demo.run_demo()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Exiting...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error in demo: {e}")
        print("\nAn error occurred. Check the logs for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
