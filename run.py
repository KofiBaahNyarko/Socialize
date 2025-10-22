#!/usr/bin/env python3
"""
Main application runner for Socialize
"""

import os
from app import create_app, socketio

# Create app instance
app = create_app()

if __name__ == '__main__':
    # Get configuration from environment
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    host = os.environ.get('FLASK_HOST', '127.0.0.1')
    port = int(os.environ.get('FLASK_PORT', 5000))
    
    # Run the application with SocketIO support
    socketio.run(app, debug=debug, host=host, port=port)
