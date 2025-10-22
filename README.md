# Socialize 🚀

A production-ready MVP social networking web app built with Flask and Bootstrap 5. Features anonymous-friendly profiles, real-time messaging, posts with likes/reposts, and a responsive UI.

## ✨ Features

- **Anonymous-friendly profiles** - Users can create accounts without email
- **Real-time direct messages** - Socket.IO powered instant messaging
- **Posts with image support** - Share text and images (2MB max)
- **Likes and reposts** - Engage with content through interactions
- **Responsive Bootstrap 5 UI** - Mobile-first design
- **Fast load times** - Flask-Caching for optimal performance
- **Real-time notifications** - Get notified of likes, reposts, follows, and messages

## 🛠 Tech Stack

- **Backend**: Python 3.11+, Flask 3.x, SQLAlchemy 2.x
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Real-time**: Flask-SocketIO, Socket.IO
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Authentication**: Flask-Login, Flask-WTF
- **Caching**: Flask-Caching (Redis in production)
- **Production**: Gunicorn, Docker

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd socialize
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env file with your configuration
   ```

5. **Initialize database**
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```

6. **Seed demo data (optional)**
   ```bash
   python -m app.seeds
   ```

7. **Run the application**
   ```bash
   flask run
   # OR
   python run.py
   ```

8. **Open your browser**
   Navigate to `http://127.0.0.1:5000`

## 📁 Project Structure

```
socialize/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration classes
│   ├── models.py                # Database models
│   ├── seeds.py                 # Demo data seeder
│   ├── blueprints/
│   │   ├── auth/                # Authentication routes
│   │   ├── feed/                # Timeline and posts
│   │   ├── messages/            # Real-time messaging
│   │   └── api/                 # JSON API endpoints
│   ├── templates/               # Jinja2 templates
│   └── static/                  # CSS, JS, images
├── migrations/                  # Database migrations
├── tests/                       # Test suite
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Docker configuration
├── docker-compose.yml           # Multi-container setup
├── run.py                       # Application runner
└── README.md                    # This file
```

## 🗄 Database Models

### User
- `id`, `email`, `password_hash`, `display_name`, `handle`
- `is_anonymous` (boolean), `bio`, `avatar_url`, `created_at`

### Post
- `id`, `user_id`, `body` (≤500 chars), `image_url`, `created_at`

### Interactions
- **Like**: `user_id`, `post_id`, `created_at` (unique constraint)
- **Repost**: `user_id`, `post_id`, `created_at` (unique constraint)
- **Follow**: `follower_id`, `followed_id` (unique constraint)

### Messaging
- **Message**: `sender_id`, `recipient_id`, `body`, `created_at`, `read_at`
- **Notification**: `user_id`, `kind`, `payload` (JSON), `created_at`, `read_at`

## 🔧 Configuration

### Environment Variables

```bash
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=sqlite:///socialize.db
# For PostgreSQL: DATABASE_URL=postgresql://user:pass@localhost/socialize

# Redis (for production)
REDIS_URL=redis://localhost:6379/0

# File Upload
MAX_CONTENT_LENGTH=2097152  # 2MB
UPLOAD_FOLDER=static/uploads
```

## 🧪 Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-flask

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_models.py
```

## 🐳 Docker Deployment

### Development with Docker Compose

```bash
# Start all services
docker-compose up

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment

```bash
# Build image
docker build -t socialize .

# Run container
docker run -p 5000:5000 \
  -e DATABASE_URL=postgresql://user:pass@host:port/db \
  -e REDIS_URL=redis://host:6379/0 \
  socialize
```

## 📊 API Endpoints

### Authentication
- `POST /signup` - Create account
- `POST /login` - User login
- `GET /logout` - User logout
- `GET /@<handle>` - User profile

### Feed
- `GET /` - Home timeline
- `POST /compose` - Create post
- `GET /post/<id>` - Post detail
- `GET /trending` - Trending posts

### Messages
- `GET /messages` - Inbox
- `GET /messages/<handle>` - Conversation

### API (JSON)
- `POST /api/like/<post_id>` - Toggle like
- `POST /api/repost/<post_id>` - Toggle repost
- `POST /api/follow/<user_id>` - Toggle follow
- `GET /api/posts` - Get posts (paginated)
- `GET /api/notifications` - Get notifications
- `GET /api/search?q=query` - Search users/posts

## 🔌 Socket.IO Events

### Client → Server
- `dm:send` - Send direct message
- `dm:typing` - Typing indicator
- `join_conversation` - Join conversation room
- `leave_conversation` - Leave conversation room

### Server → Client
- `dm:new` - New message received
- `dm:sent` - Message sent confirmation
- `dm:typing` - User typing indicator
- `notify` - New notification

## 🎨 Frontend Features

- **Progressive Enhancement** - Server-rendered pages + AJAX
- **Real-time Updates** - Socket.IO for live interactions
- **Responsive Design** - Mobile-first Bootstrap 5
- **Image Upload** - Drag & drop with preview
- **Character Counter** - Real-time post length tracking
- **Toast Notifications** - User feedback for actions
- **Infinite Scroll** - Load more posts seamlessly

## 🚀 Production Checklist

### Security
- [ ] Change default `SECRET_KEY`
- [ ] Use HTTPS in production
- [ ] Set secure session cookies
- [ ] Implement rate limiting
- [ ] Validate file uploads
- [ ] Use environment variables for secrets

### Performance
- [ ] Enable Redis caching
- [ ] Use PostgreSQL for production
- [ ] Configure Gunicorn workers
- [ ] Set up CDN for static files
- [ ] Enable gzip compression
- [ ] Add database indexes

### Monitoring
- [ ] Set up logging
- [ ] Monitor database performance
- [ ] Track user metrics
- [ ] Set up error tracking
- [ ] Configure health checks

## 🔮 Next Features

### Phase 2
- [ ] **Search & Discovery** - Advanced search with hashtags
- [ ] **Image Hosting** - S3 integration for scalable storage
- [ ] **Deployment** - One-click deploy to Render/Heroku
- [ ] **Mobile App** - React Native companion app

### Phase 3
- [ ] **Analytics Dashboard** - User engagement metrics
- [ ] **Content Moderation** - Automated content filtering
- [ ] **API Rate Limiting** - Protect against abuse
- [ ] **Push Notifications** - Mobile notification support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: Check this README and inline code comments
- **Issues**: Open an issue on GitHub
- **Discussions**: Use GitHub Discussions for questions

## 🎯 Demo Data

The seed script creates:
- **5 demo users** (3 registered, 2 anonymous)
- **20 sample posts** with varied content
- **Random likes and reposts** for engagement
- **3 conversation threads** with messages
- **Follow relationships** between users

Run `python -m app.seeds` to populate your database with demo data.

---

**Built with ❤️ using Flask, Bootstrap 5, and Socket.IO**