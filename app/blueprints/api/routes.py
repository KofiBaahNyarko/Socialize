from flask import request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import User, Post, Like, Repost, Notification
from app.blueprints.api import bp

@bp.route('/like/<int:post_id>', methods=['POST'])
@login_required
def toggle_like(post_id):
    post = Post.query.get_or_404(post_id)
    
    # Check if already liked
    existing_like = Like.query.filter_by(user_id=current_user.id, post_id=post_id).first()
    
    if existing_like:
        # Unlike
        db.session.delete(existing_like)
        action = 'unliked'
    else:
        # Like
        like = Like(user_id=current_user.id, post_id=post_id)
        db.session.add(like)
        
        # Create notification for post author
        if post.user_id != current_user.id:
            notification = Notification(
                user_id=post.user_id,
                kind='like',
                payload={
                    'liker_id': current_user.id,
                    'liker_handle': current_user.handle,
                    'post_id': post_id
                }
            )
            db.session.add(notification)
        
        action = 'liked'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'action': action,
        'like_count': post.like_count()
    })

@bp.route('/repost/<int:post_id>', methods=['POST'])
@login_required
def toggle_repost(post_id):
    post = Post.query.get_or_404(post_id)
    
    # Check if already reposted
    existing_repost = Repost.query.filter_by(user_id=current_user.id, post_id=post_id).first()
    
    if existing_repost:
        # Unrepost
        db.session.delete(existing_repost)
        action = 'unreposted'
    else:
        # Repost
        repost = Repost(user_id=current_user.id, post_id=post_id)
        db.session.add(repost)
        
        # Create notification for post author
        if post.user_id != current_user.id:
            notification = Notification(
                user_id=post.user_id,
                kind='repost',
                payload={
                    'reposter_id': current_user.id,
                    'reposter_handle': current_user.handle,
                    'post_id': post_id
                }
            )
            db.session.add(notification)
        
        action = 'reposted'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'action': action,
        'repost_count': post.repost_count()
    })

@bp.route('/follow/<int:user_id>', methods=['POST'])
@login_required
def toggle_follow(user_id):
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        return jsonify({'error': 'Cannot follow yourself'}), 400
    
    if current_user.is_following(user):
        current_user.unfollow(user)
        action = 'unfollowed'
    else:
        current_user.follow(user)
        
        # Create notification
        notification = Notification(
            user_id=user.id,
            kind='follow',
            payload={
                'follower_id': current_user.id,
                'follower_handle': current_user.handle
            }
        )
        db.session.add(notification)
        action = 'followed'
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'action': action
    })

@bp.route('/posts')
def get_posts():
    """Get posts with pagination"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if current_user.is_authenticated:
        posts = current_user.get_feed_posts(page=page, per_page=per_page)
    else:
        posts = Post.query.order_by(Post.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    return jsonify({
        'posts': [post.to_dict() for post in posts.items],
        'has_next': posts.has_next,
        'has_prev': posts.has_prev,
        'page': posts.page,
        'pages': posts.pages,
        'total': posts.total
    })

@bp.route('/notifications')
@login_required
def get_notifications():
    """Get user notifications"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    notifications = current_user.notifications.order_by(
        Notification.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'notifications': [notif.to_dict() for notif in notifications.items],
        'has_next': notifications.has_next,
        'has_prev': notifications.has_prev,
        'page': notifications.page,
        'pages': notifications.pages,
        'total': notifications.total
    })

@bp.route('/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    notification = Notification.query.filter_by(
        id=notification_id, 
        user_id=current_user.id
    ).first_or_404()
    
    notification.mark_as_read()
    
    return jsonify({'success': True})

@bp.route('/notifications/read_all', methods=['POST'])
@login_required
def mark_all_notifications_read():
    """Mark all notifications as read"""
    current_user.notifications.filter_by(read_at=None).update({
        'read_at': db.func.now()
    })
    db.session.commit()
    
    return jsonify({'success': True})

@bp.route('/search')
def search():
    """Search users and posts"""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'error': 'Search query required'}), 400
    
    # Search users
    users = User.query.filter(
        (User.handle.contains(query)) | 
        (User.display_name.contains(query))
    ).limit(10).all()
    
    # Search posts
    posts = Post.query.filter(Post.body.contains(query))\
        .order_by(Post.created_at.desc())\
        .limit(10).all()
    
    return jsonify({
        'users': [user.to_dict() for user in users],
        'posts': [post.to_dict() for post in posts]
    })
