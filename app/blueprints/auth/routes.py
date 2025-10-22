from flask import render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import User
from app.blueprints.auth import bp
import os
import secrets
import string

@bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        display_name = data.get('display_name', '').strip()
        handle = data.get('handle', '').strip()
        
        # Validate required fields
        if not display_name:
            if request.is_json:
                return jsonify({'error': 'Display name is required'}), 400
            flash('Display name is required', 'error')
            return render_template('auth/signup.html')
        
        if not handle:
            if request.is_json:
                return jsonify({'error': 'Handle is required'}), 400
            flash('Handle is required', 'error')
            return render_template('auth/signup.html')
        
        # Check if handle already exists
        if User.query.filter_by(handle=handle).first():
            if request.is_json:
                return jsonify({'error': 'Handle already taken'}), 400
            flash('Handle already taken', 'error')
            return render_template('auth/signup.html')
        
        # Check if email already exists (if provided)
        if email and User.query.filter_by(email=email).first():
            if request.is_json:
                return jsonify({'error': 'Email already registered'}), 400
            flash('Email already registered', 'error')
            return render_template('auth/signup.html')
        
        # Create user
        user = User(
            email=email if email else None,
            display_name=display_name,
            handle=handle,
            is_anonymous=not bool(email and password)
        )
        
        if password:
            user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        
        if request.is_json:
            return jsonify({'success': True, 'user': user.to_dict()})
        
        flash('Account created successfully!', 'success')
        return redirect(url_for('feed.home'))
    
    return render_template('auth/signup.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        email_or_handle = data.get('email_or_handle', '').strip()
        password = data.get('password', '')
        
        # Find user by email or handle
        user = User.query.filter(
            (User.email == email_or_handle) | (User.handle == email_or_handle)
        ).first()
        
        if user and user.check_password(password):
            login_user(user)
            
            if request.is_json:
                return jsonify({'success': True, 'user': user.to_dict()})
            
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('feed.home'))
        else:
            if request.is_json:
                return jsonify({'error': 'Invalid credentials'}), 401
            flash('Invalid email/handle or password', 'error')
    
    return render_template('auth/login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))

@bp.route('/@<handle>')
def profile(handle):
    from app.models import Post
    user = User.query.filter_by(handle=handle).first_or_404()
    page = request.args.get('page', 1, type=int)
    posts = user.posts.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    is_following = False
    if current_user.is_authenticated:
        is_following = current_user.is_following(user)
    
    return render_template('auth/profile.html', 
                         user=user, 
                         posts=posts, 
                         is_following=is_following)

@bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        display_name = data.get('display_name', '').strip()
        bio = data.get('bio', '').strip()
        email = data.get('email', '').strip()
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        
        if display_name:
            current_user.display_name = display_name
        
        if bio is not None:
            current_user.bio = bio
        
        if email and email != current_user.email:
            if User.query.filter_by(email=email).first():
                if request.is_json:
                    return jsonify({'error': 'Email already taken'}), 400
                flash('Email already taken', 'error')
                return render_template('auth/settings.html')
            current_user.email = email
            current_user.is_anonymous = False
        
        if new_password:
            if not current_user.check_password(current_password):
                if request.is_json:
                    return jsonify({'error': 'Current password is incorrect'}), 400
                flash('Current password is incorrect', 'error')
                return render_template('auth/settings.html')
            current_user.set_password(new_password)
        
        db.session.commit()
        
        if request.is_json:
            return jsonify({'success': True, 'user': current_user.to_dict()})
        
        flash('Settings updated successfully!', 'success')
        return redirect(url_for('auth.settings'))
    
    return render_template('auth/settings.html')

@bp.route('/about')
def about():
    return render_template('about.html')
