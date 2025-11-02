from flask import Blueprint

# Create authentication blueprint
auth = Blueprint('auth', __name__)

# Import routes at the bottom to avoid circular imports
from . import routes, forms
