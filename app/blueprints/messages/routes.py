from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from flask_socketio import emit, join_room, leave_room
from app import db, socketio
from app.models import User, Message, Notification
from app.blueprints.messages import bp
from datetime import datetime

@bp.route('/')
@login_required
def inbox():
    # Get all conversations for current user
    conversations = db.session.query(Message)\
        .filter((Message.sender_id == current_user.id) | (Message.recipient_id == current_user.id))\
        .order_by(Message.created_at.desc())\
        .all()
    
    # Group by conversation partner
    conv_dict = {}
    for msg in conversations:
        partner_id = msg.sender_id if msg.recipient_id == current_user.id else msg.recipient_id
        if partner_id not in conv_dict:
            conv_dict[partner_id] = {
                'partner': msg.sender if msg.recipient_id == current_user.id else msg.recipient,
                'last_message': msg,
                'unread_count': 0
            }
        else:
            # Update if this is a more recent message
            if msg.created_at > conv_dict[partner_id]['last_message'].created_at:
                conv_dict[partner_id]['last_message'] = msg
    
    # Count unread messages
    for partner_id, conv in conv_dict.items():
        unread_count = Message.query.filter(
            Message.sender_id == partner_id,
            Message.recipient_id == current_user.id,
            Message.read_at.is_(None)
        ).count()
        conv['unread_count'] = unread_count
    
    conversations = list(conv_dict.values())
    conversations.sort(key=lambda x: x['last_message'].created_at, reverse=True)
    
    return render_template('messages/inbox.html', conversations=conversations)

@bp.route('/<handle>')
@login_required
def conversation(handle):
    user = User.query.filter_by(handle=handle).first_or_404()
    
    if user.id == current_user.id:
        flash('Cannot message yourself', 'error')
        return redirect(url_for('messages.inbox'))
    
    # Get messages between current user and target user
    messages = Message.query.filter(
        ((Message.sender_id == current_user.id) & (Message.recipient_id == user.id)) |
        ((Message.sender_id == user.id) & (Message.recipient_id == current_user.id))
    ).order_by(Message.created_at.asc()).all()
    
    # Mark messages as read
    for message in messages:
        if message.recipient_id == current_user.id and not message.read_at:
            message.mark_as_read()
    
    return render_template('messages/conversation.html', 
                         user=user, 
                         messages=messages)

@socketio.on('connect')
@login_required
def handle_connect():
    """Handle user connection to SocketIO"""
    join_room(f"user_{current_user.id}")
    emit('status', {'msg': f'{current_user.handle} connected'}, room=f"user_{current_user.id}")

@socketio.on('disconnect')
@login_required
def handle_disconnect():
    """Handle user disconnection from SocketIO"""
    leave_room(f"user_{current_user.id}")

@socketio.on('dm:send')
@login_required
def handle_send_message(data):
    """Handle sending a direct message"""
    to_user_id = data.get('to_user_id')
    body = data.get('body', '').strip()
    
    if not to_user_id or not body:
        emit('error', {'msg': 'Invalid message data'})
        return
    
    # Verify recipient exists
    recipient = User.query.get(to_user_id)
    if not recipient:
        emit('error', {'msg': 'Recipient not found'})
        return
    
    # Create message
    message = Message(
        sender_id=current_user.id,
        recipient_id=to_user_id,
        body=body
    )
    
    db.session.add(message)
    
    # Create notification
    notification = Notification(
        user_id=to_user_id,
        kind='message',
        payload={
            'sender_id': current_user.id,
            'sender_handle': current_user.handle,
            'message_id': message.id
        }
    )
    db.session.add(notification)
    db.session.commit()
    
    # Emit to recipient
    emit('dm:new', {
        'message': message.to_dict(),
        'sender': current_user.to_dict()
    }, room=f"user_{to_user_id}")
    
    # Emit to sender (confirmation)
    emit('dm:sent', {'message': message.to_dict()})

@socketio.on('dm:typing')
@login_required
def handle_typing(data):
    """Handle typing indicator"""
    to_user_id = data.get('to_user_id')
    is_typing = data.get('is_typing', False)
    
    if to_user_id:
        emit('dm:typing', {
            'from_user_id': current_user.id,
            'from_handle': current_user.handle,
            'is_typing': is_typing
        }, room=f"user_{to_user_id}")

@socketio.on('join_conversation')
@login_required
def handle_join_conversation(data):
    """Join a conversation room"""
    other_user_id = data.get('other_user_id')
    if other_user_id:
        room = f"conversation_{min(current_user.id, other_user_id)}_{max(current_user.id, other_user_id)}"
        join_room(room)
        emit('joined_conversation', {'room': room})

@socketio.on('leave_conversation')
@login_required
def handle_leave_conversation(data):
    """Leave a conversation room"""
    other_user_id = data.get('other_user_id')
    if other_user_id:
        room = f"conversation_{min(current_user.id, other_user_id)}_{max(current_user.id, other_user_id)}"
        leave_room(room)
        emit('left_conversation', {'room': room})
