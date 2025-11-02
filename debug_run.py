import os
import sys
import traceback

def run_app():
    try:
        # Set environment variables
        os.environ['FLASK_APP'] = 'app.py'
        os.environ['FLASK_DEBUG'] = '1'
        
        print("Starting VIORA application...")
        
        # Import the app after setting environment variables
        from app import app, db
        
        print("App imported successfully")
        print(f" * Environment: {app.config.get('ENV', 'Not set')}")
        print(f" * Debug mode: {app.debug}")
        print(" * Database URI:", app.config.get('SQLALCHEMY_DATABASE_URI'))
        
        # Initialize database
        with app.app_context():
            print("Creating database tables...")
            db.create_all()
            print("Database tables created")
        
        print(" * Please access the application at http://localhost:5000")
        
        # Run the app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print("\n=== ERROR ===")
        print(f"Error: {str(e)}")
        print("\n=== Traceback ===")
        traceback.print_exc()
        input("\nPress Enter to exit...")
        sys.exit(1)

if __name__ == '__main__':
    run_app()
