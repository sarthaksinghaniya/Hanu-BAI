"""
Web Demo for HANU-BAI Python Documentation Search
"""
from flask import Flask, render_template, request, jsonify
from modules.python_docs import PythonDocsSearch
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
docs_search = PythonDocsSearch()

# Sample demo queries for the web interface
DEMO_QUERIES = [
    "list comprehension",
    "dictionary methods",
    "decorators",
    "context managers",
    "generators",
    "async/await"
]

DEMO_TOPICS = [
    "list",
    "dict",
    "os.path",
    "datetime",
    "json",
    "re"
]

@app.route('/')
def index():
    """Render the main demo page"""
    return render_template('demo.html', 
                         demo_queries=DEMO_QUERIES,
                         demo_topics=DEMO_TOPICS)

@app.route('/search', methods=['POST'])
def search():
    """Handle search requests"""
    data = request.get_json()
    query = data.get('query', '').strip()
    
    if not query:
        return jsonify({"error": "Empty query"}), 400
    
    try:
        result = docs_search.search_python_docs(query)
        return jsonify({
            "success": True,
            "query": query,
            "response": result["response"],
            "source": result.get("source", "python_docs")
        })
    except Exception as e:
        logger.error(f"Search error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/help', methods=['POST'])
def help_topic():
    """Handle help topic requests"""
    data = request.get_json()
    topic = data.get('topic', '').strip()
    
    if not topic:
        return jsonify({"error": "No topic provided"}), 400
    
    try:
        help_text = docs_search.get_help_on_topic(topic)
        return jsonify({
            "success": True,
            "topic": topic,
            "response": help_text
        })
    except Exception as e:
        logger.error(f"Help error: {e}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    import os
    os.makedirs('templates', exist_ok=True)
    
    # Run the Flask app
    app.run(debug=True, port=5000)
