import os
import sys
from backend import create_app

# Ensure required directories exist
os.makedirs('backend/static/uploads', exist_ok=True)
os.makedirs('instance', exist_ok=True)

# Create app via factory
app = create_app()

if __name__ == '__main__':
    try:
        print("Starting VIORA application...")
        print(f" * Environment: {app.config.get('ENV', 'development')}")
        print(f" * Debug mode: {app.debug}")
        print(" * Please access the application at http://localhost:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error starting the application: {e}")
        sys.exit(1)

