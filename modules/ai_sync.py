# AI module switching for HANU-BAI
# Switches between different AI models (GPT4All, O3, Claude, etc.)

class AISync:
    def __init__(self):
        """Initialize the AI synchronization module"""
        self.current_model = None
        self.available_models = [
            "GPT-4o", 
            "GPT4All", 
            "Claude Sommet", 
            "O3", 
            "QueenCoder", 
            "SWE-1"
        ]
    
    def switch_ai_model(self, model_name):
        """Switch to a different AI model"""
        if model_name in self.available_models:
            self.current_model = model_name
            return f"Switched to {model_name}"
        else:
            return f"Model {model_name} not available"
    
    def get_current_model(self):
        """Get the currently active AI model"""
        return self.current_model
    
    def list_available_models(self):
        """List all available AI models"""
        return self.available_models
