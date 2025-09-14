# Yaqeen Islamic Search Application 🕌

A powerful Islamic Q&A search engine with advanced features, user management, and persistent storage.

## ✨ Features

### 🔍 Search Capabilities
- **Basic Search**: Quick search across all Islamic Q&A content
- **Advanced Search**: Filter by field, source, and search type
- **Smart Arabic Text Processing**: Normalized Arabic text search with diacritics handling
- **Multi-field Scoring**: Weighted search across questions and answers
- **Result Caching**: Client-side caching for improved performance

### 👤 User Management
- **User Registration**: Secure account creation with password hashing
- **Authentication**: Session-based login system
- **Profile Management**: Update username and change password
- **User Statistics**: View personal search and favorites statistics

### 🌟 Enhanced Features
- **Favorites System**: Save and manage favorite Q&A pairs
- **Search History**: Track and view search history for logged-in users
- **Autocomplete**: Smart search suggestions based on history
- **Responsive Design**: Works on desktop and mobile devices

### 🗄️ Persistent Storage
- **SQLite Database**: Reliable local database storage
- **User Data**: Secure storage of user accounts and preferences
- **Search Analytics**: Track search patterns and popular queries
- **Data Integrity**: Foreign key constraints and proper indexing

## 🚀 Getting Started

### Prerequisites
- Python 3.7 or higher
- Flask 3.1.2 or compatible

### Installation & Setup

1. **Navigate to the project directory**
   ```bash
   cd C:\Users\Dr\Desktop\error_handel\error_handel\project25
   ```

2. **Install dependencies** (if not already installed)
   ```bash
   pip install flask
   ```

3. **Run the application**
   ```bash
   python backend/app.py
   ```

4. **Access the application**
   - Open your web browser
   - Navigate to: `http://127.0.0.1:5000`

## 🛠️ API Endpoints

### Authentication
- `POST /register` - Register new user
- `POST /login` - User login
- `POST /logout` - User logout
- `GET /session-check` - Check authentication status

### Search
- `GET /search?query=<term>` - Basic search
- `GET /advanced-search?query=<term>&field=<field>&source=<source>&type=<type>` - Advanced search

### User Management
- `POST /update-profile` - Update user profile
- `POST /change-password` - Change user password
- `GET /user-stats` - Get user statistics

### Favorites
- `GET /api/favorites` - Get user favorites
- `POST /api/favorites` - Add to favorites
- `DELETE /api/favorites` - Remove from favorites

### History
- `GET /api/search-history` - Get search history

## 📊 Database Schema

### Tables
- **users**: User account information
- **user_favorites**: Saved Q&A pairs
- **search_history**: User search logs
- **user_sessions**: Session management (future feature)

### Key Features
- Automatic database initialization
- Foreign key constraints
- Performance indexes
- Data integrity validation

## 🔧 Configuration

### Environment Variables
The app uses secure random secrets and configurable session timeouts:
- Session lifetime: 24 hours
- Database path: `yaqeen_app.db`
- Debug mode: Enabled for development

## 🎨 Frontend Features

### Enhanced UI Components
- **Advanced Search Modal**: Full-featured search interface
- **Result Display**: Clean, organized search results
- **User Dashboard**: Profile and statistics view
- **Responsive Layout**: Mobile-friendly design

### JavaScript Enhancements
- `answerSearch.js`: Advanced search functionality with caching
- `search.js`: Basic search with history management
- `Authorization.js`: User authentication handling

## 📁 Project Structure

```
project25/
├── backend/
│   ├── app.py                 # Main Flask application
│   ├── templates/             # HTML templates
│   │   ├── alyaqeen.html     # Home page
│   │   ├── LoginPage.html    # Login page
│   │   ├── RegisterPage.html # Registration page
│   │   └── ...               # Other pages
│   └── static/               # Static assets
│       ├── css/              # Stylesheets
│       ├── js/               # JavaScript files
│       ├── img/              # Images
│       └── Reem_Kufi/        # Arabic fonts
├── yaqeen_app.db            # SQLite database (auto-created)
└── README.md                # This file
```

## 🔒 Security Features

- **Password Hashing**: Secure password storage using Werkzeug
- **Session Management**: Secure session handling with timeouts
- **Input Validation**: Comprehensive input sanitization
- **SQL Injection Protection**: Parameterized queries
- **Authentication Required**: Protected endpoints for user data

## 📈 Performance Optimizations

- **Database Indexing**: Optimized queries with proper indexes
- **Client-side Caching**: Reduced server requests
- **Efficient Search**: Multi-field weighted scoring system
- **Connection Management**: Proper database connection handling

## 🌐 Supported Languages

- **Arabic**: Full Arabic text processing and normalization
- **English**: Mixed language search support
- **RTL Support**: Right-to-left layout for Arabic content

## 📝 Usage Examples

### Basic Search
```javascript
// Search for Islamic content
fetch('/search?query=الصلاة')
  .then(response => response.json())
  .then(data => console.log(data));
```

### Advanced Search
```javascript
// Advanced search with filters
fetch('/advanced-search?query=الزكاة&field=main question&source=Bayanelislam&type=contains')
  .then(response => response.json())
  .then(data => console.log(data));
```

### Add to Favorites
```javascript
// Add Q&A to favorites
fetch('/api/favorites', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    question: 'ما هي أركان الإسلام؟',
    answer: 'أركان الإسلام خمسة...',
    source: 'Bayanelislam'
  })
});
```

## 🐛 Troubleshooting

### Common Issues

1. **Database not found**: The app auto-creates the database on first run
2. **Font loading errors**: Fallback fonts are provided via Google Fonts
3. **Search returns no results**: Check if the data file exists in the expected locations

### Debug Mode
The app runs in debug mode by default, providing detailed error information in the browser.

## 🤝 Contributing

This is a specialized Islamic Q&A search application. Future enhancements might include:
- Advanced analytics dashboard
- Multi-language interface
- Enhanced mobile experience
- API rate limiting
- Advanced user roles

## 📄 License

This application is designed for educational and religious purposes.

---

**Made with ❤️ for the Islamic community**

*Yaqeen (يقين) means "certainty" in Arabic - helping users find certainty in Islamic knowledge.*
