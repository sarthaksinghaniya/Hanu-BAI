"""
Python Documentation Search Module for HANU-BAI
Searches Python documentation and provides answers to Python-related questions
"""
import logging
import requests
from typing import Dict, Optional
from urllib.parse import quote

logger = logging.getLogger(__name__)

class PythonDocsSearch:
    """
    Handles searching Python documentation and providing answers to Python-related questions
    """
    
    def __init__(self):
        self.base_url = "https://docs.python.org/3/search.html"
        self.search_url = "https://docs.python.org/3/search.html"
        self.cache: Dict[str, str] = {}
        
    def search_python_docs(self, query: str) -> Dict[str, str]:
        """
        Search Python documentation for the given query
        
        Args:
            query: The search query (e.g., 'how to use list comprehension')
            
        Returns:
            Dict containing search results with titles and URLs
        """
        try:
            # Check cache first
            if query.lower() in self.cache:
                return {"response": self.cache[query.lower()], "source": "cache"}
            
            # Prepare the search parameters
            params = {
                'q': query,
                'check_keywords': 'yes',
                'area': 'default'
            }
            
            # Make the request to Python docs
            response = requests.get(self.search_url, params=params, timeout=10)
            response.raise_for_status()
            
            # Parse the response (simplified example - in a real app, you'd want to parse the HTML properly)
            if response.status_code == 200:
                # This is a simplified example - in a real implementation, you'd want to parse the HTML properly
                result = {
                    "response": f"I found information about '{query}' in the Python documentation. "
                               f"You can check it out here: {self._generate_search_url(query)}",
                    "source": "python_docs"
                }
                self.cache[query.lower()] = result["response"]
                return result
                
        except requests.RequestException as e:
            logger.error(f"Error searching Python docs: {e}")
            
        return {"response": "I couldn't find information about that in the Python documentation. "
                          "Would you like me to search the web instead?", 
                "source": "error"}
    
    def _generate_search_url(self, query: str) -> str:
        """Generate a search URL for the Python documentation"""
        return f"{self.base_url}?q={quote(query)}&check_keywords=yes&area=default"
    
    def get_help_on_topic(self, topic: str) -> str:
        """
        Get help on a specific Python topic
        
        Args:
            topic: The Python topic to get help with (e.g., 'list', 'dict', 'os.path')
            
        Returns:
            Formatted help message with links to documentation
        """
        # Clean up the topic
        topic = topic.strip().lower()
        
        # Common Python topics mapping to their documentation URLs
        common_topics = {
            'list': 'https://docs.python.org/3/tutorial/datastructures.html#more-on-lists',
            'dictionary': 'https://docs.python.org/3/tutorial/datastructures.html#dictionaries',
            'string': 'https://docs.python.org/3/library/string.html',
            'os': 'https://docs.python.org/3/library/os.html',
            'function': 'https://docs.python.org/3/tutorial/controlflow.html#defining-functions',
            'class': 'https://docs.python.org/3/tutorial/classes.html',
            'module': 'https://docs.python.org/3/tutorial/modules.html',
            'exception': 'https://docs.python.org/3/tutorial/errors.html',
            'decorator': 'https://docs.python.org/3/glossary.html#term-decorator',
            'generator': 'https://docs.python.org/3/glossary.html#term-generator',
            'context manager': 'https://docs.python.org/3/library/contextlib.html',
            'asyncio': 'https://docs.python.org/3/library/asyncio.html',
            'threading': 'https://docs.python.org/3/library/threading.html',
            'multiprocessing': 'https://docs.python.org/3/library/multiprocessing.html',
            'virtual environment': 'https://docs.python.org/3/tutorial/venv.html',
            'package': 'https://docs.python.org/3/tutorial/modules.html#packages',
            'pip': 'https://packaging.python.org/tutorials/installing-packages/',
            'list comprehension': 'https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions',
            'dictionary comprehension': 'https://docs.python.org/3/tutorial/datastructures.html#dictionaries',
            'set comprehension': 'https://docs.python.org/3/tutorial/datastructures.html#sets',
            'lambda': 'https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions',
            'map': 'https://docs.python.org/3/library/functions.html#map',
            'filter': 'https://docs.python.org/3/library/functions.html#filter',
            'reduce': 'https://docs.python.org/3/library/functools.html#functools.reduce',
            'iterator': 'https://docs.python.org/3/glossary.html#term-iterator',
            'generator expression': 'https://docs.python.org/3/glossary.html#term-generator-expression',
            'decorator': 'https://docs.python.org/3/glossary.html#term-decorator',
            'contextlib': 'https://docs.python.org/3/library/contextlib.html',
            'collections': 'https://docs.python.org/3/library/collections.html',
            'itertools': 'https://docs.python.org/3/library/itertools.html',
            'functools': 'https://docs.python.org/3/library/functools.html',
            'os.path': 'https://docs.python.org/3/library/os.path.html',
            'pathlib': 'https://docs.python.org/3/library/pathlib.html',
            'datetime': 'https://docs.python.org/3/library/datetime.html',
            'json': 'https://docs.python.org/3/library/json.html',
            'pickle': 'https://docs.python.org/3/library/pickle.html',
            'sqlite3': 'https://docs.python.org/3/library/sqlite3.html',
            'subprocess': 'https://docs.python.org/3/library/subprocess.html',
            'logging': 'https://docs.python.org/3/library/logging.html',
            'unittest': 'https://docs.python.org/3/library/unittest.html',
            'pytest': 'https://docs.pytest.org/en/stable/',
            'typing': 'https://docs.python.org/3/library/typing.html',
            'dataclasses': 'https://docs.python.org/3/library/dataclasses.html',
            'enum': 'https://docs.python.org/3/library/enum.html',
            'abc': 'https://docs.python.org/3/library/abc.html',
            'argparse': 'https://docs.python.org/3/library/argparse.html',
            'configparser': 'https://docs.python.org/3/library/configparser.html',
            'csv': 'https://docs.python.org/3/library/csv.html',
            're': 'https://docs.python.org/3/library/re.html',
            'string': 'https://docs.python.org/3/library/string.html',
            'textwrap': 'https://docs.python.org/3/library/textwrap.html',
            'unicodedata': 'https://docs.python.org/3/library/unicodedata.html',
            'difflib': 'https://docs.python.org/3/library/difflib.html',
            'pprint': 'https://docs.python.org/3/library/pprint.html',
            'struct': 'https://docs.python.org/3/library/struct.html',
            'codecs': 'https://docs.python.org/3/library/codecs.html',
            'io': 'https://docs.python.org/3/library/io.html',
            'shutil': 'https://docs.python.org/3/library/shutil.html',
            'tempfile': 'https://docs.python.org/3/library/tempfile.html',
            'glob': 'https://docs.python.org/3/library/glob.html',
            'fnmatch': 'https://docs.python.org/3/library/fnmatch.html',
            'linecache': 'https://docs.python.org/3/library/linecache.html',
            'pickletools': 'https://docs.python.org/3/library/pickletools.html',
            'shelve': 'https://docs.python.org/3/library/shelve.html',
            'marshal': 'https://docs.python.org/3/library/marshal.html',
            'dbm': 'https://docs.python.org/3/library/dbm.html',
            'sqlite3': 'https://docs.python.org/3/library/sqlite3.html',
            'zlib': 'https://docs.python.org/3/library/zlib.html',
            'gzip': 'https://docs.python.org/3/library/gzip.html',
            'bz2': 'https://docs.python.org/3/library/bz2.html',
            'lzma': 'https://docs.python.org/3/library/lzma.html',
            'zipfile': 'https://docs.python.org/3/library/zipfile.html',
            'tarfile': 'https://docs.python.org/3/library/tarfile.html',
            'csv': 'https://docs.python.org/3/library/csv.html',
            'configparser': 'https://docs.python.org/3/library/configparser.html',
            'netrc': 'https://docs.python.org/3/library/netrc.html',
            'xdrlib': 'https://docs.python.org/3/library/xdrlib.html',
            'plistlib': 'https://docs.python.org/3/library/plistlib.html',
        }
        
        if topic in common_topics:
            return f"Here's the documentation for {topic}: {common_topics[topic]}"
        else:
            # If it's not a common topic, try to search for it
            search_url = self._generate_search_url(topic)
            return (f"I don't have direct documentation for '{topic}' in my quick reference. "
                   f"You can search the Python documentation here: {search_url}")

# Example usage
if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(level=logging.INFO)
    
    # Create an instance
    python_docs = PythonDocsSearch()
    
    # Example search
    print("Searching for 'list comprehension':")
    result = python_docs.search_python_docs("list comprehension")
    print(result["response"])
    
    # Example help on topic
    print("\nGetting help on 'decorator':")
    print(python_docs.get_help_on_topic("decorator"))
