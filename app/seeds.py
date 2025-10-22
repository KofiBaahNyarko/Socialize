#!/usr/bin/env python3
"""
Seed script for Socialize app
Creates demo users, posts, likes, reposts, and messages
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import User, Post, Like, Repost, Message, Follow, Notification

def create_demo_users():
    """Create demo users with different types"""
    users = []
    
    # Anonymous users
    anonymous_users = [
        {'display_name': 'Anonymous Otter', 'handle': 'otter-3842', 'bio': 'Just swimming through life 🦦'},
        {'display_name': 'Mystery Fox', 'handle': 'fox-7291', 'bio': 'Sneaky and clever 🦊'},
    ]
    
    for user_data in anonymous_users:
        user = User(
            display_name=user_data['display_name'],
            handle=user_data['handle'],
            bio=user_data['bio'],
            is_anonymous=True
        )
        db.session.add(user)
        users.append(user)
    
    # Registered users
    registered_users = [
        {
            'display_name': 'Alice Johnson',
            'handle': 'alice_dev',
            'email': 'alice@example.com',
            'password': 'password123',
            'bio': 'Full-stack developer passionate about clean code and user experience'
        },
        {
            'display_name': 'Bob Smith',
            'handle': 'bob_creator',
            'email': 'bob@example.com',
            'password': 'password123',
            'bio': 'Content creator and digital artist. Always exploring new creative horizons.'
        },
        {
            'display_name': 'Charlie Brown',
            'handle': 'charlie_tech',
            'email': 'charlie@example.com',
            'password': 'password123',
            'bio': 'Tech enthusiast and startup founder. Building the future one line of code at a time.'
        }
    ]
    
    for user_data in registered_users:
        user = User(
            display_name=user_data['display_name'],
            handle=user_data['handle'],
            email=user_data['email'],
            bio=user_data['bio'],
            is_anonymous=False
        )
        user.set_password(user_data['password'])
        db.session.add(user)
        users.append(user)
    
    db.session.commit()
    print(f"Created {len(users)} users")
    return users

def create_demo_posts(users):
    """Create demo posts with varied content"""
    posts = []
    
    # Sample post content
    post_contents = [
        "Just finished building an amazing new feature! The satisfaction of seeing everything work perfectly is unmatched. 🚀",
        "Coffee and code - the perfect combination for a productive day. Who else is coding late tonight? ☕",
        "Beautiful sunset today. Sometimes you need to step away from the screen and appreciate the world around you. 🌅",
        "Working on a new project that I'm really excited about. Can't wait to share it with everyone!",
        "Learning a new framework today. The documentation is surprisingly good, which is rare these days. 📚",
        "Team meeting went great! Love working with such talented people who share the same vision.",
        "Debugging session: 3 hours in, still haven't found the issue. But I'm getting closer! 🔍",
        "Just deployed to production. Fingers crossed everything works as expected! 🤞",
        "Weekend project: Building a small tool to automate some of my daily tasks. Already saving time! ⚡",
        "Code review feedback was really helpful. Always appreciate when someone takes the time to give constructive criticism.",
        "New keyboard arrived today. The typing experience is so much better now! ⌨️",
        "Pair programming session was incredibly productive. Two minds are definitely better than one!",
        "Refactoring old code and it's like archaeology - discovering how things used to work. 🏺",
        "User feedback is in and it's overwhelmingly positive! Makes all the hard work worth it.",
        "Just discovered a new library that solves exactly the problem I was working on. The open source community is amazing!",
        "Standup meeting was quick and efficient today. Love when the team is in sync!",
        "Working from home today. The flexibility is great but I do miss the office energy sometimes.",
        "Just finished reading an interesting article about software architecture. Always learning something new!",
        "Database migration went smoothly. Always a relief when these things work on the first try! 🎉",
        "Code coverage is up to 90%! Quality over quantity, but it's nice to have both."
    ]
    
    # Create posts for each user
    for user in users:
        # Each user gets 2-4 posts
        num_posts = random.randint(2, 4)
        user_posts = random.sample(post_contents, num_posts)
        
        for content in user_posts:
            # Random creation time within the last 7 days
            created_at = datetime.utcnow() - timedelta(
                days=random.randint(0, 7),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            post = Post(
                user_id=user.id,
                body=content,
                created_at=created_at
            )
            db.session.add(post)
            posts.append(post)
    
    db.session.commit()
    print(f"Created {len(posts)} posts")
    return posts

def create_demo_interactions(users, posts):
    """Create likes, reposts, and follows"""
    
    # Create follows (users follow each other)
    for user in users:
        # Each user follows 1-3 other users
        num_follows = random.randint(1, 3)
        other_users = [u for u in users if u.id != user.id]
        followed_users = random.sample(other_users, min(num_follows, len(other_users)))
        
        for followed_user in followed_users:
            if not user.is_following(followed_user):
                user.follow(followed_user)
                
                # Create notification
                notification = Notification(
                    user_id=followed_user.id,
                    kind='follow',
                    payload={
                        'follower_id': user.id,
                        'follower_handle': user.handle
                    }
                )
                db.session.add(notification)
    
    # Create likes and reposts
    for post in posts:
        # Random users like this post
        num_likes = random.randint(0, len(users) - 1)
        likers = random.sample(users, num_likes)
        
        for liker in likers:
            if liker.id != post.user_id:  # Don't like own posts
                like = Like(user_id=liker.id, post_id=post.id)
                db.session.add(like)
                
                # Create notification
                notification = Notification(
                    user_id=post.user_id,
                    kind='like',
                    payload={
                        'liker_id': liker.id,
                        'liker_handle': liker.handle,
                        'post_id': post.id
                    }
                )
                db.session.add(notification)
        
        # Random users repost this post
        num_reposts = random.randint(0, len(users) // 2)
        reposters = random.sample(users, min(num_reposts, len(users)))
        
        for reposter in reposters:
            if reposter.id != post.user_id:  # Don't repost own posts
                repost = Repost(user_id=reposter.id, post_id=post.id)
                db.session.add(repost)
                
                # Create notification
                notification = Notification(
                    user_id=post.user_id,
                    kind='repost',
                    payload={
                        'reposter_id': reposter.id,
                        'reposter_handle': reposter.handle,
                        'post_id': post.id
                    }
                )
                db.session.add(notification)
    
    db.session.commit()
    print("Created likes, reposts, and follows")

def create_demo_messages(users):
    """Create demo direct messages"""
    messages = []
    
    # Create conversations between random user pairs
    for i in range(3):  # 3 conversations
        user1, user2 = random.sample(users, 2)
        
        # Create 3-5 messages in each conversation
        num_messages = random.randint(3, 5)
        message_contents = [
            "Hey! How's it going?",
            "Pretty good! Working on some exciting new features.",
            "That sounds awesome! What kind of features?",
            "Mostly UI improvements and performance optimizations.",
            "Nice! I'd love to see them when they're ready.",
            "Definitely! I'll share the demo link when it's done.",
            "Perfect! Looking forward to it.",
            "Thanks for the chat! Talk to you later.",
            "You too! Have a great day!"
        ]
        
        conversation_messages = random.sample(message_contents, num_messages)
        
        for j, content in enumerate(conversation_messages):
            # Alternate between users
            sender = user1 if j % 2 == 0 else user2
            recipient = user2 if j % 2 == 0 else user1
            
            # Random time within the last 3 days
            created_at = datetime.utcnow() - timedelta(
                days=random.randint(0, 3),
                hours=random.randint(0, 23),
                minutes=random.randint(0, 59)
            )
            
            message = Message(
                sender_id=sender.id,
                recipient_id=recipient.id,
                body=content,
                created_at=created_at
            )
            db.session.add(message)
            messages.append(message)
            
            # Create notification for recipient
            notification = Notification(
                user_id=recipient.id,
                kind='message',
                payload={
                    'sender_id': sender.id,
                    'sender_handle': sender.handle,
                    'message_id': message.id
                }
            )
            db.session.add(notification)
    
    db.session.commit()
    print(f"Created {len(messages)} messages")
    return messages

def main():
    """Main seed function"""
    app = create_app()
    
    with app.app_context():
        print("Starting database seeding...")
        
        # Clear existing data
        print("Clearing existing data...")
        db.drop_all()
        db.create_all()
        
        # Create demo data
        print("Creating demo users...")
        users = create_demo_users()
        
        print("Creating demo posts...")
        posts = create_demo_posts(users)
        
        print("Creating interactions...")
        create_demo_interactions(users, posts)
        
        print("Creating messages...")
        create_demo_messages(users)
        
        print("\n🎉 Database seeding completed!")
        print(f"Created {len(users)} users:")
        for user in users:
            print(f"  - @{user.handle} ({user.display_name})")
        
        print(f"\nCreated {len(posts)} posts")
        print("Created likes, reposts, follows, and messages")
        print("\nYou can now run the application with: flask run")

if __name__ == '__main__':
    main()
