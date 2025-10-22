"""
Test cases for models
"""

import pytest
from app import create_app, db
from app.models import User, Post, Like, Repost, Message, Follow, Notification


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
def anonymous_user(app):
    """Create anonymous user"""
    user = User(
        display_name='Anonymous User',
        handle='anonymous-1234',
        is_anonymous=True
    )
    db.session.add(user)
    db.session.commit()
    return user


class TestUser:
    """Test User model"""
    
    def test_user_creation(self, app):
        """Test user creation"""
        user = User(
            display_name='John Doe',
            handle='johndoe',
            email='john@example.com',
            is_anonymous=False
        )
        user.set_password('password123')
        
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.display_name == 'John Doe'
        assert user.handle == 'johndoe'
        assert user.email == 'john@example.com'
        assert user.is_anonymous is False
        assert user.check_password('password123')
        assert not user.check_password('wrongpassword')
    
    def test_anonymous_user_creation(self, app):
        """Test anonymous user creation"""
        user = User(
            display_name='Anonymous User',
            handle='otter-3842',
            is_anonymous=True
        )
        
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.is_anonymous is True
        assert user.handle == 'otter-3842'
    
    def test_user_following(self, app, user):
        """Test user following functionality"""
        other_user = User(
            display_name='Other User',
            handle='otheruser',
            is_anonymous=False
        )
        db.session.add(other_user)
        db.session.commit()
        
        # Initially not following
        assert not user.is_following(other_user)
        
        # Follow user
        user.follow(other_user)
        assert user.is_following(other_user)
        
        # Unfollow user
        user.unfollow(other_user)
        assert not user.is_following(other_user)
    
    def test_user_feed_posts(self, app, user):
        """Test user feed posts"""
        # Create a post
        post = Post(
            user_id=user.id,
            body='Test post content'
        )
        db.session.add(post)
        db.session.commit()
        
        # Get feed posts
        feed_posts = user.get_feed_posts()
        assert len(feed_posts.items) == 1
        assert feed_posts.items[0].body == 'Test post content'


class TestPost:
    """Test Post model"""
    
    def test_post_creation(self, app, user):
        """Test post creation"""
        post = Post(
            user_id=user.id,
            body='This is a test post',
            image_url='test.jpg'
        )
        
        db.session.add(post)
        db.session.commit()
        
        assert post.id is not None
        assert post.user_id == user.id
        assert post.body == 'This is a test post'
        assert post.image_url == 'test.jpg'
        assert post.author == user
    
    def test_post_likes(self, app, user):
        """Test post likes"""
        post = Post(
            user_id=user.id,
            body='Test post'
        )
        db.session.add(post)
        db.session.commit()
        
        # Initially no likes
        assert post.like_count() == 0
        assert not post.is_liked_by(user)
        
        # Add like
        like = Like(user_id=user.id, post_id=post.id)
        db.session.add(like)
        db.session.commit()
        
        assert post.like_count() == 1
        assert post.is_liked_by(user)
    
    def test_post_reposts(self, app, user):
        """Test post reposts"""
        post = Post(
            user_id=user.id,
            body='Test post'
        )
        db.session.add(post)
        db.session.commit()
        
        # Initially no reposts
        assert post.repost_count() == 0
        assert not post.is_reposted_by(user)
        
        # Add repost
        repost = Repost(user_id=user.id, post_id=post.id)
        db.session.add(repost)
        db.session.commit()
        
        assert post.repost_count() == 1
        assert post.is_reposted_by(user)


class TestMessage:
    """Test Message model"""
    
    def test_message_creation(self, app, user):
        """Test message creation"""
        other_user = User(
            display_name='Other User',
            handle='otheruser',
            is_anonymous=False
        )
        db.session.add(other_user)
        db.session.commit()
        
        message = Message(
            sender_id=user.id,
            recipient_id=other_user.id,
            body='Hello, how are you?'
        )
        
        db.session.add(message)
        db.session.commit()
        
        assert message.id is not None
        assert message.sender_id == user.id
        assert message.recipient_id == other_user.id
        assert message.body == 'Hello, how are you?'
        assert message.sender == user
        assert message.recipient == other_user
        assert message.read_at is None
    
    def test_message_mark_as_read(self, app, user):
        """Test marking message as read"""
        other_user = User(
            display_name='Other User',
            handle='otheruser',
            is_anonymous=False
        )
        db.session.add(other_user)
        db.session.commit()
        
        message = Message(
            sender_id=user.id,
            recipient_id=other_user.id,
            body='Test message'
        )
        db.session.add(message)
        db.session.commit()
        
        assert message.read_at is None
        
        message.mark_as_read()
        assert message.read_at is not None


class TestNotification:
    """Test Notification model"""
    
    def test_notification_creation(self, app, user):
        """Test notification creation"""
        notification = Notification(
            user_id=user.id,
            kind='like',
            payload={'liker_id': 123, 'post_id': 456}
        )
        
        db.session.add(notification)
        db.session.commit()
        
        assert notification.id is not None
        assert notification.user_id == user.id
        assert notification.kind == 'like'
        assert notification.payload == {'liker_id': 123, 'post_id': 456}
        assert notification.read_at is None
    
    def test_notification_mark_as_read(self, app, user):
        """Test marking notification as read"""
        notification = Notification(
            user_id=user.id,
            kind='like',
            payload={'liker_id': 123, 'post_id': 456}
        )
        db.session.add(notification)
        db.session.commit()
        
        assert notification.read_at is None
        
        notification.mark_as_read()
        assert notification.read_at is not None
