import os
import sys

def run_app():
    # Set environment variables
    os.environ['FLASK_APP'] = 'app.py'
    os.environ['FLASK_DEBUG'] = '1'
    
    # Import the app after setting environment variables
    from app import app
    
    try:
        print("Starting VIORA application...")
        print(f" * Environment: {app.config['ENV']}")
        print(f" * Debug mode: {app.debug}")
        print(" * Please access the application at http://localhost:5000")
        
        # Run the app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error starting the application: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    run_app()
