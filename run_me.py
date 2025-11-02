print("Hello from VIORA!")
print("If you can see this message, Python is working!")

# Test Flask installation
try:
    from flask import Flask
    app = Flask(__name__)
    
    @app.route('/')
    def hello():
        return "<h1>VIORA is working! 🚀</h1>"
    
    print("\nFlask is installed and working!")
    print("Starting test server at http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")
    
    app.run(debug=True, port=5000)
    
except ImportError:
    print("\nFlask is not installed. Please run: pip install flask")
    input("Press Enter to exit...")
