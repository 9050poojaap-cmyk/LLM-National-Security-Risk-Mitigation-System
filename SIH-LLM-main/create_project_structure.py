import os

def create_project_structure():
    """Create the project directory structure"""
    directories = [
        'app',
        'app/models',
        'app/templates',
        'app/static/css',
        'app/static/js',
        'data',
        'data/datasets',
        'data/models',
        'notebooks',
        'tests'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

if __name__ == "__main__":
    create_project_structure()
