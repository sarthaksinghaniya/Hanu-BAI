# User profile management for HANU-BAI
# Knowledge of Sarthak & Team INFYNECT

class UserProfile:
    def __init__(self):
        self.team_info = {
            "team_name": "INFYNECT",
            "members": [
                {"name": "Sarthak", "role": "HR & AIML Engineer"},
                {"name": "Vishal", "role": "Full Stack Developer"},
                {"name": "Shubh", "role": "Backbone & Full Stack Dev"},
                {"name": "Yashraj", "role": "Backend Developer"},
                {"name": "Yashashvi", "role": "Frontend Developer"},
                {"name": "Vaishnavi", "role": "Backend & Flask Deployer"},
                {"name": "Dev", "role": "Team Lead & AIML Engineer"}
            ]
        }
    
    def get_team_member(self, name):
        """Retrieve information about a specific team member"""
        for member in self.team_info["members"]:
            if member["name"].lower() == name.lower():
                return member
        return None
