"""
Test cases for routes
"""

import pytest
import json
from app import create_app, db
from app.models import User, Post, Like, Repost


@pytest.fixture
def app():
    """Create test app"""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture
def user(app):
    """Create test user"""
    user = User(
        display_name='Test User',
        handle='testuser',
        email='test@example.com',
        is_anonymous=False
    )
    user.set_password('password123')
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def auth_headers(client, user):
    """Get authentication headers"""
    response = client.post('/login', json={
        'email_or_handle': 'test@example.com',
        'password': 'password123'
    })
    return {'Content-Type': 'application/json'}


class TestAuthRoutes:
    """Test authentication routes"""
    
    def test_signup_get(self, client):
        """Test signup page GET"""
        response = client.get('/signup')
        assert response.status_code == 200
        assert b'Sign Up' in response.data
    
    def test_signup_post(self, client):
        """Test user signup"""
        response = client.post('/signup', json={
            'display_name': 'New User',
            'handle': 'newuser',
            'email': 'new@example.com',
            'password': 'password123'
        })
        assert response.status_code == 200
        assert response.json['success'] is True
        
        # Check user was created
        user = User.query.filter_by(handle='newuser').first()
        assert user is not None
        assert user.display_name == 'New User'
        assert user.email == 'new@example.com'
    
    def test_login_get(self, client):
        """Test login page GET"""
        response = client.get('/login')
        assert response.status_code == 200
        assert b'Login' in response.data
    
    def test_login_post(self, client, user):
        """Test user login"""
        response = client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        assert response.status_code == 200
        assert response.json['success'] is True
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post('/login', json={
            'email_or_handle': 'nonexistent@example.com',
            'password': 'wrongpassword'
        })
        assert response.status_code == 401
        assert 'error' in response.json
    
    def test_logout(self, client, user):
        """Test user logout"""
        # Login first
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        response = client.get('/logout')
        assert response.status_code == 302  # Redirect


class TestFeedRoutes:
    """Test feed routes"""
    
    def test_home_page(self, client):
        """Test home page"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Socialize' in response.data
    
    def test_compose_post(self, client, user):
        """Test post creation"""
        # Login first
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        response = client.post('/compose', json={
            'body': 'This is a test post'
        })
        assert response.status_code == 200
        assert response.json['success'] is True
        
        # Check post was created
        post = Post.query.filter_by(body='This is a test post').first()
        assert post is not None
        assert post.user_id == user.id
    
    def test_compose_post_empty(self, client, user):
        """Test post creation with empty body"""
        # Login first
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        response = client.post('/compose', json={
            'body': ''
        })
        assert response.status_code == 400
        assert 'error' in response.json
    
    def test_trending_page(self, client):
        """Test trending page"""
        response = client.get('/trending')
        assert response.status_code == 200
        assert b'Trending' in response.data


class TestAPIRoutes:
    """Test API routes"""
    
    def test_like_post(self, client, user):
        """Test liking a post"""
        # Create a post
        post = Post(
            user_id=user.id,
            body='Test post for liking'
        )
        db.session.add(post)
        db.session.commit()
        
        # Login
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        # Like the post
        response = client.post(f'/api/like/{post.id}')
        assert response.status_code == 200
        assert response.json['success'] is True
        assert response.json['action'] == 'liked'
        assert response.json['like_count'] == 1
        
        # Unlike the post
        response = client.post(f'/api/like/{post.id}')
        assert response.status_code == 200
        assert response.json['action'] == 'unliked'
        assert response.json['like_count'] == 0
    
    def test_repost_post(self, client, user):
        """Test reposting a post"""
        # Create a post
        post = Post(
            user_id=user.id,
            body='Test post for reposting'
        )
        db.session.add(post)
        db.session.commit()
        
        # Login
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        # Repost the post
        response = client.post(f'/api/repost/{post.id}')
        assert response.status_code == 200
        assert response.json['success'] is True
        assert response.json['action'] == 'reposted'
        assert response.json['repost_count'] == 1
        
        # Unrepost the post
        response = client.post(f'/api/repost/{post.id}')
        assert response.status_code == 200
        assert response.json['action'] == 'unreposted'
        assert response.json['repost_count'] == 0
    
    def test_follow_user(self, client, user):
        """Test following a user"""
        # Create another user
        other_user = User(
            display_name='Other User',
            handle='otheruser',
            is_anonymous=False
        )
        db.session.add(other_user)
        db.session.commit()
        
        # Login
        client.post('/login', json={
            'email_or_handle': 'test@example.com',
            'password': 'password123'
        })
        
        # Follow the user
        response = client.post(f'/api/follow/{other_user.id}')
        assert response.status_code == 200
        assert response.json['success'] is True
        assert response.json['action'] == 'followed'
        
        # Unfollow the user
        response = client.post(f'/api/follow/{other_user.id}')
        assert response.status_code == 200
        assert response.json['action'] == 'unfollowed'
    
    def test_get_posts(self, client, user):
        """Test getting posts via API"""
        # Create some posts
        for i in range(5):
            post = Post(
                user_id=user.id,
                body=f'Test post {i}'
            )
            db.session.add(post)
        db.session.commit()
        
        response = client.get('/api/posts')
        assert response.status_code == 200
        data = response.json
        assert 'posts' in data
        assert len(data['posts']) == 5
        assert 'has_next' in data
        assert 'has_prev' in data
    
    def test_search(self, client, user):
        """Test search functionality"""
        response = client.get('/api/search?q=test')
        assert response.status_code == 200
        data = response.json
        assert 'users' in data
        assert 'posts' in data
