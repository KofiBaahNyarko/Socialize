from flask import render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import User, Post, Like, Repost, Notification
from app.blueprints.feed import bp
import os
import uuid
from PIL import Image

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def resize_image(image_path, max_size=(800, 600)):
    """Resize image to max_size while maintaining aspect ratio"""
    try:
        with Image.open(image_path) as img:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(image_path, optimize=True, quality=85)
    except Exception as e:
        print(f"Error resizing image: {e}")

@bp.route('/')
def home():
    if current_user.is_authenticated:
        page = request.args.get('page', 1, type=int)
        posts = current_user.get_feed_posts(page=page, per_page=20)
        return render_template('feed/home.html', posts=posts)
    else:
        # Show public posts for anonymous users
        page = request.args.get('page', 1, type=int)
        posts = Post.query.order_by(Post.created_at.desc()).paginate(
            page=page, per_page=20, error_out=False
        )
        return render_template('feed/home.html', posts=posts)

@bp.route('/compose', methods=['POST'])
@login_required
def compose():
    data = request.get_json() if request.is_json else request.form
    
    body = data.get('body', '').strip()
    if not body:
        if request.is_json:
            return jsonify({'error': 'Post body is required'}), 400
        flash('Post body is required', 'error')
        return redirect(url_for('feed.home'))
    
    if len(body) > 500:
        if request.is_json:
            return jsonify({'error': 'Post too long (max 500 characters)'}), 400
        flash('Post too long (max 500 characters)', 'error')
        return redirect(url_for('feed.home'))
    
    # Handle image upload
    image_url = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Generate unique filename
            ext = filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4()}.{ext}"
            
            # Create upload directory if it doesn't exist
            upload_dir = os.path.join(current_app.static_folder, 'uploads', 'post_images')
            os.makedirs(upload_dir, exist_ok=True)
            
            file_path = os.path.join(upload_dir, unique_filename)
            file.save(file_path)
            
            # Resize image
            resize_image(file_path)
            
            image_url = f"uploads/post_images/{unique_filename}"
    
    # Create post
    post = Post(
        user_id=current_user.id,
        body=body,
        image_url=image_url
    )
    
    db.session.add(post)
    db.session.commit()
    
    if request.is_json:
        return jsonify({'success': True, 'post': post.to_dict()})
    
    flash('Post created successfully!', 'success')
    return redirect(url_for('feed.home'))

@bp.route('/post/<int:post_id>')
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    is_liked = False
    is_reposted = False
    
    if current_user.is_authenticated:
        is_liked = post.is_liked_by(current_user)
        is_reposted = post.is_reposted_by(current_user)
    
    return render_template('feed/post_detail.html', 
                         post=post, 
                         is_liked=is_liked, 
                         is_reposted=is_reposted)

@bp.route('/follow/<handle>', methods=['POST'])
@login_required
def follow_user(handle):
    user = User.query.filter_by(handle=handle).first_or_404()
    
    if user.id == current_user.id:
        if request.is_json:
            return jsonify({'error': 'Cannot follow yourself'}), 400
        flash('Cannot follow yourself', 'error')
        return redirect(url_for('auth.profile', handle=handle))
    
    if current_user.is_following(user):
        current_user.unfollow(user)
        action = 'unfollowed'
    else:
        current_user.follow(user)
        # Create notification
        notification = Notification(
            user_id=user.id,
            kind='follow',
            payload={'follower_id': current_user.id, 'follower_handle': current_user.handle}
        )
        db.session.add(notification)
        action = 'followed'
    
    db.session.commit()
    
    if request.is_json:
        return jsonify({'success': True, 'action': action})
    
    flash(f'Successfully {action} {user.handle}', 'success')
    return redirect(url_for('auth.profile', handle=handle))

@bp.route('/trending')
def trending():
    # Simple trending algorithm: posts with most likes in last 24 hours
    from datetime import datetime, timedelta
    from app.models import Like
    yesterday = datetime.utcnow() - timedelta(days=1)
    
    trending_posts = db.session.query(Post)\
        .join(Like)\
        .filter(Post.created_at >= yesterday)\
        .group_by(Post.id)\
        .order_by(db.func.count(Like.id).desc())\
        .limit(20)\
        .all()
    
    return render_template('feed/trending.html', posts=trending_posts)
