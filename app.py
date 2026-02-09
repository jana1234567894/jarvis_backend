"""
BLUETON Mobile Backend API
==========================

REST API for the BLUETON mobile app.
Provides endpoints for:
- Voice agent connection
- WhatsApp message notifications
- System automation commands
- User authentication

100% FREE - Deployable on Render.com/Railway free tier
"""

import os
import json
import logging
from datetime import datetime
from typing import Optional, Dict, List
from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable cross-origin for mobile app

# In-memory storage (use Redis/Firebase in production)
pending_messages: List[Dict] = []
notification_queue: List[Dict] = []
active_sessions: Dict[str, Dict] = {}


# ============ AUTH MIDDLEWARE ============

def require_auth(f):
    """Simple auth middleware - expand with Firebase Auth in production."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'error': 'No authorization header'}), 401
        
        # Basic token validation (use Firebase/JWT in production)
        token = auth_header.replace('Bearer ', '')
        if len(token) < 10:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(*args, **kwargs)
    return decorated


# ============ HEALTH CHECK ============

@app.route('/')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'service': 'BLUETON Mobile Backend',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })


# ============ WHATSAPP ENDPOINTS ============

@app.route('/api/whatsapp/messages', methods=['GET'])
@require_auth
def get_pending_messages():
    """
    Get pending WhatsApp messages for notification.
    
    Returns:
        List of unread messages
    """
    return jsonify({
        'messages': pending_messages,
        'count': len(pending_messages)
    })


@app.route('/api/whatsapp/messages', methods=['POST'])
def receive_message():
    """
    Receive new WhatsApp message from bridge.
    
    Body:
        - sender: Contact name
        - message: Message text
        - timestamp: When received
    """
    data = request.json
    
    message = {
        'id': len(pending_messages) + 1,
        'sender': data.get('sender', 'Unknown'),
        'message': data.get('message', ''),
        'timestamp': data.get('timestamp', datetime.now().isoformat()),
        'read': False
    }
    
    pending_messages.append(message)
    logger.info(f"📱 New message from {message['sender']}")
    
    # Add to notification queue
    notification_queue.append({
        'type': 'whatsapp',
        'title': f"Message from {message['sender']}",
        'body': message['message'][:100],
        'data': message
    })
    
    return jsonify({'status': 'received', 'id': message['id']})


@app.route('/api/whatsapp/reply', methods=['POST'])
@require_auth
def send_reply():
    """
    Send WhatsApp reply.
    
    Body:
        - recipient: Contact name
        - message: Reply text
    """
    data = request.json
    recipient = data.get('recipient')
    message = data.get('message')
    
    if not recipient or not message:
        return jsonify({'error': 'Missing recipient or message'}), 400
    
    # TODO: Forward to WhatsApp bridge
    logger.info(f"📤 Reply to {recipient}: {message[:50]}...")
    
    return jsonify({
        'status': 'sent',
        'recipient': recipient,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/whatsapp/messages/<int:message_id>/read', methods=['POST'])
@require_auth
def mark_read(message_id: int):
    """Mark message as read."""
    for msg in pending_messages:
        if msg['id'] == message_id:
            msg['read'] = True
            return jsonify({'status': 'marked_read'})
    
    return jsonify({'error': 'Message not found'}), 404


# ============ NOTIFICATIONS ============

@app.route('/api/notifications', methods=['GET'])
@require_auth
def get_notifications():
    """Get pending push notifications."""
    notifications = notification_queue.copy()
    notification_queue.clear()
    
    return jsonify({
        'notifications': notifications,
        'count': len(notifications)
    })


# ============ AUTOMATION COMMANDS ============

@app.route('/api/commands/execute', methods=['POST'])
@require_auth
def execute_command():
    """
    Execute automation command.
    
    Body:
        - command: Command type (play_music, volume_up, etc.)
        - target: android/windows
        - params: Command parameters
    """
    data = request.json
    command = data.get('command')
    target = data.get('target', 'windows')
    params = data.get('params', {})
    
    logger.info(f"🎮 Command: {command} on {target}")
    
    # TODO: Forward to appropriate automation module
    
    return jsonify({
        'status': 'executed',
        'command': command,
        'target': target,
        'timestamp': datetime.now().isoformat()
    })


# ============ SESSION MANAGEMENT ============

@app.route('/api/session/start', methods=['POST'])
@require_auth
def start_session():
    """Start a new voice session."""
    data = request.json
    user_id = data.get('user_id', 'anonymous')
    
    session = {
        'id': f"session_{len(active_sessions) + 1}",
        'user_id': user_id,
        'started': datetime.now().isoformat(),
        'status': 'active'
    }
    
    active_sessions[session['id']] = session
    
    return jsonify(session)


@app.route('/api/session/<session_id>/end', methods=['POST'])
@require_auth
def end_session(session_id: str):
    """End a voice session."""
    if session_id in active_sessions:
        active_sessions[session_id]['status'] = 'ended'
        active_sessions[session_id]['ended'] = datetime.now().isoformat()
        return jsonify({'status': 'ended'})
    
    return jsonify({'error': 'Session not found'}), 404


# ============ DEVICE STATUS ============

@app.route('/api/status/devices', methods=['GET'])
@require_auth
def get_device_status():
    """Get connected device statuses."""
    # TODO: Query actual device status
    return jsonify({
        'android': {
            'connected': True,
            'device': 'SM-G781B',
            'battery': 19
        },
        'windows': {
            'connected': True,
            'computer': 'JANA'
        },
        'whatsapp': {
            'connected': False,
            'status': 'bridge_not_running'
        }
    })


# ============ STARTUP ============

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    
    logger.info(f"🚀 Starting BLUETON Mobile Backend on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug)
