import os
import json
import re
import sqlite3
from flask import Flask, request, jsonify, render_template, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from difflib import SequenceMatcher
import unicodedata
from datetime import datetime, timedelta
import secrets
import logging
from contextlib import contextmanager
from pathlib import Path

from flask import Flask, render_template
app = Flask(__name__)

@app.route("/")
def home():
    return render_template('flask app')

if __name__=="__main__":
    app.run(host='0.0.0.0', debug=True)



# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Flask app setup
app = Flask(__name__, template_folder="templates")
app.secret_key = secrets.token_hex(16)  # Generate a secure secret key
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

# Global search engine instance
global_search_engine = None

# Database configuration
DATABASE_PATH = 'yaqeen_app.db'

# Database functions
def get_db_connection():
    """Get database connection with row factory for easier access."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_db_connection()
    try:
        yield conn
    finally:
        conn.close()

def init_database():
    """Initialize database with required tables."""
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            );
            
            CREATE TABLE IF NOT EXISTS user_favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                answer_text TEXT NOT NULL,
                source TEXT,
                url TEXT,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                query TEXT NOT NULL,
                results_count INTEGER DEFAULT 0,
                search_type TEXT DEFAULT 'basic',
                search_field TEXT,
                search_source TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            
            -- Indexes for better performance
            CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
            CREATE INDEX IF NOT EXISTS idx_favorites_user ON user_favorites (user_id);
            CREATE INDEX IF NOT EXISTS idx_search_user ON search_history (user_id);
            CREATE INDEX IF NOT EXISTS idx_search_timestamp ON search_history (timestamp);
            CREATE INDEX IF NOT EXISTS idx_sessions_token ON user_sessions (session_token);
            CREATE INDEX IF NOT EXISTS idx_sessions_user ON user_sessions (user_id);
        ''')
        conn.commit()
        logger.info('Database initialized successfully')

# User management functions
def create_user(username, email, password):
    """Create a new user in the database."""
    password_hash = generate_password_hash(password)
    
    with get_db() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                (username, email, password_hash)
            )
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError('Email already exists')

def get_user_by_email(email):
    """Get user by email address."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, username, email, password_hash, created_at, last_login FROM users WHERE email = ? AND is_active = 1',
            (email,)
        )
        return cursor.fetchone()

def update_user_login(user_id):
    """Update user's last login timestamp."""
    with get_db() as conn:
        conn.execute(
            'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
            (user_id,)
        )
        conn.commit()

def update_user_profile(user_id, username):
    """Update user profile information."""
    with get_db() as conn:
        conn.execute(
            'UPDATE users SET username = ? WHERE id = ?',
            (username, user_id)
        )
        conn.commit()

def update_user_password(user_id, new_password):
    """Update user password."""
    password_hash = generate_password_hash(new_password)
    
    with get_db() as conn:
        conn.execute(
            'UPDATE users SET password_hash = ? WHERE id = ?',
            (password_hash, user_id)
        )
        conn.commit()

def get_user_stats(user_id):
    """Get user statistics from database."""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Get user info
        cursor.execute('SELECT created_at, last_login FROM users WHERE id = ?', (user_id,))
        user_info = cursor.fetchone()
        
        # Get search count
        cursor.execute('SELECT COUNT(*) as search_count FROM search_history WHERE user_id = ?', (user_id,))
        search_count = cursor.fetchone()['search_count']
        
        # Get favorites count
        cursor.execute('SELECT COUNT(*) as favorites_count FROM user_favorites WHERE user_id = ?', (user_id,))
        favorites_count = cursor.fetchone()['favorites_count']
        
        # Get total users count
        cursor.execute('SELECT COUNT(*) as total_users FROM users WHERE is_active = 1')
        total_users = cursor.fetchone()['total_users']
        
        return {
            'searches_count': search_count,
            'favorites_count': favorites_count,
            'account_created': user_info['created_at'] if user_info else None,
            'last_login': user_info['last_login'] if user_info else None,
            'total_users': total_users
        }

# Favorites management
def add_favorite(user_id, question_text, answer_text, source=None, url=None):
    """Add a favorite question/answer for user."""
    with get_db() as conn:
        cursor = conn.cursor()
        # Check if already exists
        cursor.execute(
            'SELECT id FROM user_favorites WHERE user_id = ? AND question_text = ?',
            (user_id, question_text)
        )
        if cursor.fetchone():
            return False  # Already exists
        
        cursor.execute(
            'INSERT INTO user_favorites (user_id, question_text, answer_text, source, url) VALUES (?, ?, ?, ?, ?)',
            (user_id, question_text, answer_text, source, url)
        )
        conn.commit()
        return True

def get_user_favorites(user_id, limit=50):
    """Get user's favorite questions/answers."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT question_text, answer_text, source, url, added_at FROM user_favorites WHERE user_id = ? ORDER BY added_at DESC LIMIT ?',
            (user_id, limit)
        )
        return cursor.fetchall()

def remove_favorite(user_id, question_text):
    """Remove a favorite question/answer."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM user_favorites WHERE user_id = ? AND question_text = ?',
            (user_id, question_text)
        )
        conn.commit()
        return cursor.rowcount > 0

# Search history management
def add_search_history(user_id, query, results_count, search_type='basic', search_field=None, search_source=None):
    """Add search to history."""
    with get_db() as conn:
        conn.execute(
            'INSERT INTO search_history (user_id, query, results_count, search_type, search_field, search_source) VALUES (?, ?, ?, ?, ?, ?)',
            (user_id, query, results_count, search_type, search_field, search_source)
        )
        conn.commit()

def get_user_search_history(user_id, limit=20):
    """Get user's search history."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT query, results_count, search_type, timestamp FROM search_history WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?',
            (user_id, limit)
        )
        return cursor.fetchall()

class IslamicSearchEngine:
    def __init__(self):
        self.documents = None
        self.processed_documents = None  # Pre-processed documents cache
        self.word_index = {}  # Inverted index for faster search
        self.synonym_cache = {}  # Cache for synonym expansion
        self.query_cache = {}  # Cache for search results
        self.arabic_synonyms = {
            # Prayer related terms
            'صلاة': ['صلاه', 'الصلاة', 'الصلاه', 'نماز', 'عبادة', 'تعبد', 'دعاء'],
            'زكاة': ['زكاه', 'الزكاة', 'الزكاه', 'صدقة', 'مال'],
            'حج': ['الحج', 'حجة', 'الحجة', 'عمرة', 'العمرة', 'مناسك', 'طواف'],
            'صوم': ['صيام', 'الصوم', 'الصيام', 'رمضان', 'إمساك'],
            
            # Allah and religious terms
            'الله': ['رب', 'الرب', 'الخالق', 'العزيز', 'الرحمن', 'الرحيم', 'القدير', 'العظيم'],
            'نبي': ['رسول', 'الرسول', 'النبي', 'محمد', 'النبي محمد', 'خاتم الأنبياء'],
            
            # Paradise and Hell
            'جنة': ['الجنة', 'فردوس', 'الفردوس', 'جنات النعيم', 'دار السلام'],
            'نار': ['النار', 'جهنم', 'الجحيم', 'عذاب', 'عقاب'],
            
            # Islamic pillars
            'شهادة': ['الشهادة', 'شهادتان', 'الشهادتان', 'إيمان', 'توحيد'],
            'إسلام': ['الإسلام', 'دين', 'الدين', 'مسلم', 'مسلمين'],
            'إيمان': ['الإيمان', 'مؤمن', 'مؤمنين', 'تصديق', 'يقين'],
            
            # Worship and ethics
            'توبة': ['التوبة', 'استغفار', 'إنابة', 'رجوع'],
            'حلال': ['الحلال', 'مباح', 'جائز', 'مشروع'],
            'حرام': ['الحرام', 'محرم', 'ممنوع', 'محظور'],
            'حجاب': ['الحجاب', 'خمار', 'ستر', 'عفاف'],
            'نكاح': ['النكاح', 'زواج', 'الزواج', 'عقد الزواج'],
            
            # Death and afterlife
            'موت': ['الموت', 'وفاة', 'الوفاة', 'منية'],
            'آخرة': ['الآخرة', 'يوم الدين', 'يوم القيامة', 'حساب'],
            
            # Knowledge and learning
            'علم': ['العلم', 'فقه', 'الفقه', 'دراسة', 'تعلم'],
            'قرآن': ['القرآن', 'القرآن الكريم', 'كتاب الله', 'المصحف'],
            'حديث': ['الحديث', 'سنة', 'السنة', 'حديث نبوي']
        }
        self.stop_words = {
            'في', 'من', 'إلى', 'على', 'عن', 'مع', 'هذا', 'هذه', 'ذلك', 'تلك',
            'التي', 'الذي', 'التي', 'اللذان', 'اللتان', 'الذين', 'اللاتي', 'اللواتي',
            'كان', 'كانت', 'يكون', 'تكون', 'أن', 'إن', 'لكن', 'لكن', 'غير',
            'سوف', 'قد', 'لقد', 'كل', 'بعض', 'جميع', 'أي', 'كيف', 'متى', 'أين'
        }

    def get_source_from_url(self, url):
        """Derive the source from the URL based on its domain."""
        if "bayanelislam.net" in url:
            return "Bayanelislam"
        elif "fiqh.islamonline.net" in url:
            return "IslamOnline"
        elif "example-other-source.com" in url:
            return "OtherSource"
        else:
            return "Unknown"

    def normalize_text(self, text):
        """Normalize Arabic and English text for better search."""
        if not text:
            return ""
        
        # Handle Arabic text normalization
        # Remove diacritics (Tashkeel)
        arabic_diacritics = '\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0653\u0654\u0655\u0656\u0657\u0658\u0659\u065A\u065B\u065C\u065D\u065E\u065F\u0670\u0671'
        for diacritic in arabic_diacritics:
            text = text.replace(diacritic, '')
        
        # Normalize different forms of Arabic letters
        text = text.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
        text = text.replace('ة', 'ه')
        text = text.replace('ى', 'ي')
        
        # General normalization
        text = unicodedata.normalize('NFKC', text)
        text = text.lower().strip()
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def expand_query_with_synonyms(self, query):
        """Expand query with Arabic synonyms for better matching."""
        words = self.normalize_text(query).split()
        expanded_words = set(words)  # Use set to avoid duplicates
        
        for word in words:
            # Add synonyms for each word if exists
            if word in self.arabic_synonyms:
                expanded_words.update(self.arabic_synonyms[word])
            
            # Also check if the word is a synonym of any key
            for key, synonyms in self.arabic_synonyms.items():
                if word in synonyms:
                    expanded_words.add(key)
                    expanded_words.update(synonyms)
        
        return list(expanded_words)
    
    def remove_stop_words(self, words):
        """Remove Arabic stop words from word list."""
        return [word for word in words if word not in self.stop_words and len(word) > 1]
    
    def fuzzy_match(self, word1, word2, threshold=0.7):
        """Check if two words match with fuzzy logic."""
        if not word1 or not word2:
            return False
        
        # Direct match
        if word1 == word2:
            return True
        
        # Substring matching for Arabic roots
        if len(word1) >= 3 and len(word2) >= 3:
            if word1 in word2 or word2 in word1:
                return True
        
        # Sequence similarity
        similarity = SequenceMatcher(None, word1, word2).ratio()
        return similarity >= threshold
    
    def calculate_enhanced_similarity(self, query, text):
        """Enhanced similarity calculation with synonyms and fuzzy matching."""
        if not query or not text:
            return 0.0
        
        # Expand query with synonyms
        expanded_query_words = self.expand_query_with_synonyms(query)
        expanded_query_words = self.remove_stop_words(expanded_query_words)
        
        text_normalized = self.normalize_text(text)
        text_words = text_normalized.split()
        text_words = self.remove_stop_words(text_words)
        
        if not expanded_query_words or not text_words:
            return 0.0
        
        score = 0.0
        total_matches = 0
        
        # Exact and fuzzy word matching
        for query_word in expanded_query_words:
            word_matched = False
            
            for text_word in text_words:
                # Exact match (highest score)
                if query_word == text_word:
                    score += 3.0
                    word_matched = True
                    break
                # Fuzzy match (medium score)
                elif self.fuzzy_match(query_word, text_word):
                    score += 1.5
                    word_matched = True
            
            # Partial text matching
            if not word_matched and query_word in text_normalized:
                score += 1.0
                word_matched = True
            
            if word_matched:
                total_matches += 1
        
        # Phrase matching bonus
        query_normalized = self.normalize_text(query)
        if query_normalized in text_normalized:
            score += len(expanded_query_words) * 0.5
        
        # Coverage bonus (how many query words were matched)
        if expanded_query_words:
            coverage_ratio = total_matches / len(expanded_query_words)
            score += coverage_ratio * 2.0
        
        # Length normalization (prevent very short texts from getting high scores unfairly)
        if len(text_normalized) < 50:
            score *= 0.8
        
        return score

    def build_inverted_index(self):
        """Build inverted index for fast word-based searches."""
        self.word_index = {}
        
        for doc_idx, doc in enumerate(self.documents):
            # Extract all words from searchable fields
            all_words = set()
            
            for field in ['main question', 'question', 'similar question', 
                         'answer summary', 'answer detailed', 'final answer']:
                text = doc.get(field, '')
                if text:
                    words = self.remove_stop_words(self.normalize_text(text).split())
                    all_words.update(words)
            
            # Add to inverted index
            for word in all_words:
                if len(word) > 1:  # Skip single characters
                    if word not in self.word_index:
                        self.word_index[word] = []
                    self.word_index[word].append(doc_idx)
        
        print(f"Built inverted index with {len(self.word_index)} unique words")
    
    def get_candidate_documents(self, query_words):
        """Get candidate documents using inverted index for faster filtering."""
        if not self.word_index:
            return list(range(len(self.documents)))
        
        candidate_docs = set()
        
        for word in query_words:
            if word in self.word_index:
                candidate_docs.update(self.word_index[word])
            
            # Also check synonyms
            if word in self.arabic_synonyms:
                for synonym in self.arabic_synonyms[word]:
                    if synonym in self.word_index:
                        candidate_docs.update(self.word_index[synonym])
        
        return list(candidate_docs) if candidate_docs else list(range(len(self.documents)))
    
    def load_documents(self, documents):
        """Load documents for searching with performance optimizations."""
        self.documents = documents
        
        # Process documents for better searching
        print(f"Processing {len(self.documents)} documents...")
        
        for doc in self.documents:
            doc["source"] = self.get_source_from_url(doc.get("URL", ""))
            
            # Pre-normalize and cache important fields
            doc["_normalized_main"] = self.normalize_text(doc.get("main question", ""))
            doc["_normalized_question"] = self.normalize_text(doc.get("question", ""))
            doc["_normalized_similar"] = self.normalize_text(doc.get("similar question", ""))
            doc["_normalized_summary"] = self.normalize_text(doc.get("answer summary", ""))
            doc["_normalized_detailed"] = self.normalize_text(doc.get("answer detailed", ""))
            doc["_normalized_final"] = self.normalize_text(doc.get("final answer", ""))
            
            # Create searchable text combining all relevant fields
            searchable_fields = [
                doc["_normalized_main"],
                doc["_normalized_question"],
                doc["_normalized_similar"],
                doc["_normalized_summary"],
                doc["_normalized_detailed"],
                doc["_normalized_final"]
            ]
            doc["searchable_text"] = " ".join(filter(None, searchable_fields))
        
        # Build inverted index for faster searches
        self.build_inverted_index()
        
        print(f"✅ Loaded and indexed {len(self.documents)} documents for fast searching")

    def calculate_similarity(self, query, text):
        """Calculate similarity between query and text."""
        if not query or not text:
            return 0.0
        
        query_normalized = self.normalize_text(query)
        text_normalized = self.normalize_text(text)
        
        if not query_normalized or not text_normalized:
            return 0.0
        
        score = 0.0
        query_words = query_normalized.split()
        text_words = text_normalized.split()
        
        # Exact word matching (highest score)
        for word in query_words:
            if len(word) < 2:  # Skip very short words
                continue
            if word in text_words:
                score += 2.0
            elif word in text_normalized:  # Partial matching
                score += 1.0
        
        # Partial word matching for Arabic roots
        for query_word in query_words:
            if len(query_word) >= 3:
                for text_word in text_words:
                    if len(text_word) >= 3:
                        # Check if query word is substring of text word or vice versa
                        if query_word in text_word or text_word in query_word:
                            score += 0.5
        
        # Phrase matching bonus
        if query_normalized in text_normalized:
            score += len(query_words) * 0.5
        
        # Sequence similarity for overall text structure
        if len(query_normalized) > 5 and len(text_normalized) > 5:
            sequence_similarity = SequenceMatcher(None, query_normalized, text_normalized).ratio()
            score += sequence_similarity * 0.3
        
        return score

    def search(self, query, num_results=10):
        """Ultra-optimized enhanced search with caching and early termination."""
        if not self.documents:
            return []
        
        if not query.strip():
            return []
        
        # Check query cache first
        cache_key = f"{query.strip().lower()}_{num_results}"
        if cache_key in self.query_cache:
            print(f"💾 Cache hit for query: '{query}'")
            return self.query_cache[cache_key]
        
        # Pre-process query
        query_normalized = self.normalize_text(query)
        query_words = self.remove_stop_words(query_normalized.split())
        
        if not query_words:
            return []
        
        # Get candidate documents using inverted index for faster filtering
        candidate_indices = self.get_candidate_documents(query_words)
        
        # Limit candidates for very common words to avoid processing too many
        if len(candidate_indices) > 100:
            # Sort by frequency and take top candidates
            candidate_indices = candidate_indices[:100]
        
        # Only search through candidate documents instead of all documents
        results = []
        for doc_idx in candidate_indices:
            doc = self.documents[doc_idx]
            
            # Quick relevance check before expensive similarity calculation
            searchable_text = doc.get("searchable_text", "")
            if not any(word in searchable_text for word in query_words[:3]):  # Check first 3 words only
                continue
            
            # Use pre-normalized fields for faster similarity calculation
            main_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_main", "")) * 3
            question_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_question", "")) * 2
            similar_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_similar", "")) * 2
            summary_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_summary", "")) * 2
            detailed_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_detailed", "")) * 1.5
            final_score = self.calculate_enhanced_similarity(query, doc.get("_normalized_final", "")) * 1
            
            total_score = main_score + question_score + similar_score + summary_score + detailed_score + final_score
            
            # Skip documents with very low scores to save processing time
            if total_score < 0.5:
                continue
            
            # Additional scoring bonuses
            # Boost for trusted sources
            if doc.get('source') in ['Bayanelislam', 'IslamOnline']:
                total_score *= 1.2
            
            # Boost for documents with comprehensive answers
            if doc.get('answer detailed') and len(doc.get('answer detailed', '')) > 200:
                total_score *= 1.1
            
            doc_copy = doc.copy()
            doc_copy["score"] = total_score
            doc_copy["match_type"] = "enhanced"
            results.append(doc_copy)
        
        # Sort by score in descending order
        results.sort(key=lambda x: x["score"], reverse=True)
        final_results = results[:num_results]
        
        # Cache the results (limit cache size to prevent memory issues)
        if len(self.query_cache) < 1000:
            self.query_cache[cache_key] = final_results
        
        print(f"⚡ Ultra-fast search: checked {len(candidate_indices)} candidates, found {len(results)} results for query: '{query}'")
        return final_results

    def advanced_search(self, query, field='all', source='all', search_type='contains', num_results=20):
        """Perform advanced search with field, source, and type filtering."""
        if not self.documents:
            return []
        
        if not query.strip():
            return []
        
        results = []
        query_normalized = self.normalize_text(query)
        
        for doc in self.documents:
            # Filter by source if specified
            if source != 'all' and doc.get('source', '') != source:
                continue
            
            # Determine which fields to search in
            if field == 'all':
                search_fields = {
                    "main question": 3.0,
                    "question": 2.0,
                    "similar question": 2.0,
                    "answer summary": 2.0,
                    "answer detailed": 1.5,
                    "final answer": 1.0
                }
            else:
                search_fields = {field: 3.0}
            
            total_score = 0.0
            
            for field_name, weight in search_fields.items():
                field_text = doc.get(field_name, "")
                if not field_text:
                    continue
                
                field_normalized = self.normalize_text(field_text)
                
                # Apply search type logic
                if search_type == 'exact':
                    if query_normalized == field_normalized:
                        total_score += weight * 10.0
                    elif query_normalized in field_normalized:
                        total_score += weight * 5.0
                elif search_type == 'contains':
                    if query_normalized in field_normalized:
                        total_score += weight * 3.0
                    # Word-by-word matching
                    query_words = query_normalized.split()
                    field_words = field_normalized.split()
                    word_matches = sum(1 for word in query_words if word in field_words)
                    if word_matches > 0:
                        total_score += weight * (word_matches / len(query_words)) * 2.0
                elif search_type == 'similar':
                    similarity = self.calculate_similarity(query, field_text)
                    total_score += similarity * weight
            
            # Add relevance boosters
            if total_score > 0:
                # Boost trusted sources
                if doc.get('source') in ['Bayanelislam', 'IslamOnline']:
                    total_score += 2.0
                
                # Boost if query appears in multiple fields
                field_count = sum(1 for field_name in search_fields.keys() 
                                if query_normalized in self.normalize_text(doc.get(field_name, "")))
                if field_count > 1:
                    total_score += field_count * 0.5
                
                doc_copy = doc.copy()
                doc_copy["score"] = total_score
                doc_copy["search_type"] = search_type
                doc_copy["search_field"] = field
                doc_copy["search_source"] = source
                results.append(doc_copy)
        
        # Sort by score in descending order
        results.sort(key=lambda x: x["score"], reverse=True)
        
        print(f"Found {len(results)} advanced search results for query: '{query}'")
        return results[:num_results]

# Flask routes
@app.route('/')
def home():
    return render_template('alyaqeen.html')

@app.route('/LoginPage.html', methods=['GET'])
def login_page():
    return render_template('LoginPage.html')

@app.route('/trend-questions', methods=['GET'])
def trend_questions_page():
    # Always serve the HTML template - this is the page route
    return render_template('TrendQ.html')

@app.route('/api/trend-questions', methods=['GET'])
def trend_questions_api():
    # API endpoint for getting question data
    q_id = request.args.get('q')
    if q_id:
        return get_trending_question_data(q_id)
    else:
        return jsonify({"error": "Question ID (q) parameter is required"}), 400

@app.route('/TrendQ.html', methods=['GET'])
def trend_questions_page_legacy():
    # Legacy route for backwards compatibility
    return render_template('TrendQ.html')

@app.route('/RegisterPage.html', methods=['GET'])
def register_page():
    return render_template('RegisterPage.html')

@app.route('/Favorite.html')
def favorite_page():
    return render_template('Favorite.html')

@app.route('/EditProfile.html')
def edit_profile_page():
    return render_template('EditProfile.html')

@app.route('/ChangePassword.html', methods=['GET'])
def change_password_page():
    return render_template('ChangePassword.html')

@app.route('/Profile.html')
def profile():
    return render_template('Profile.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    # Input validation
    if not username or len(username) < 2:
        return jsonify({"error": "Username must be at least 2 characters"}), 400
    
    if not email or '@' not in email or len(email) < 5:
        return jsonify({"error": "Valid email is required"}), 400
    
    if not password or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    
    try:
        user_id = create_user(username, email, password)
        logger.info(f"User {email} registered successfully with ID {user_id}")
        return jsonify({"message": "User registered successfully!"}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({"error": "Registration failed"}), 500

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    # Input validation
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = get_user_by_email(email)
    if not user:
        return jsonify({"error": "Invalid email or password!"}), 401

    # Use secure password verification
    if not check_password_hash(user['password_hash'], password):
        return jsonify({"error": "Invalid email or password!"}), 401

    # Update login timestamp
    update_user_login(user['id'])
    
    # Don't return password in response
    user_data = {
        "username": user["username"],
        "email": user["email"]
    }
    # Create session for user
    session.permanent = True
    session['user_id'] = user['id']  # Store database ID instead of email
    session['user_email'] = user['email']
    session['username'] = user['username']
    session['logged_in'] = True
    session['login_time'] = datetime.now().isoformat()
    
    logger.info(f"User {email} logged in successfully")
    return jsonify({"message": "Login successful!", "user": user_data}), 200

@app.route('/logout', methods=['POST'])
def logout():
    if 'user_id' in session:
        logger.info(f"User {session['user_id']} logged out")
        session.clear()
        return jsonify({"message": "Logout successful!"}), 200
    else:
        return jsonify({"error": "No active session found"}), 400

@app.route('/session-check', methods=['GET'])
def session_check():
    if 'user_id' in session and session.get('logged_in'):
        # Get user from database using ID
        user = get_user_by_email(session.get('user_email', ''))
        if user:
            user_data = {
                "username": user["username"],
                "email": user["email"],
                "login_time": session.get('login_time'),
                "logged_in": True
            }
            return jsonify({"authenticated": True, "user": user_data}), 200
    
    return jsonify({"authenticated": False}), 200

@app.route('/update-profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    user_id = session['user_id']
    new_username = data.get('username', '').strip()
    
    if not new_username or len(new_username) < 2:
        return jsonify({"error": "Username must be at least 2 characters"}), 400
    
    try:
        update_user_profile(user_id, new_username)
        session['username'] = new_username
        logger.info(f"Profile updated for user {user_id}")
        return jsonify({"message": "Profile updated successfully!"}), 200
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        return jsonify({"error": "Profile update failed"}), 500

@app.route('/change-password', methods=['POST'])
def change_password():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    current_password = data.get('currentPassword', '')
    new_password = data.get('newPassword', '')
    
    if not current_password or not new_password:
        return jsonify({"error": "Both current and new passwords are required"}), 400
    
    if len(new_password) < 6:
        return jsonify({"error": "New password must be at least 6 characters"}), 400
    
    user_id = session['user_id']
    user_email = session.get('user_email', '')
    user = get_user_by_email(user_email)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Verify current password
    if not check_password_hash(user['password_hash'], current_password):
        return jsonify({"error": "Current password is incorrect"}), 401
    
    try:
        update_user_password(user_id, new_password)
        logger.info(f"Password changed for user {user_id}")
        return jsonify({"message": "Password changed successfully!"}), 200
    except Exception as e:
        logger.error(f"Password change error: {e}")
        return jsonify({"error": "Password change failed"}), 500

@app.route('/user-stats', methods=['GET'])
def user_stats():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    user_id = session['user_id']
    try:
        stats = get_user_stats(user_id)
        return jsonify(stats), 200
    except Exception as e:
        logger.error(f"User stats error: {e}")
        return jsonify({"error": "Failed to get user statistics"}), 500

# New favorites routes
@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    user_id = session['user_id']
    try:
        favorites = get_user_favorites(user_id)
        favorites_list = [
            {
                "question": fav['question_text'],
                "answer": fav['answer_text'],
                "source": fav['source'],
                "url": fav['url'],
                "added_at": fav['added_at']
            }
            for fav in favorites
        ]
        return jsonify(favorites_list), 200
    except Exception as e:
        logger.error(f"Get favorites error: {e}")
        return jsonify({"error": "Failed to get favorites"}), 500

@app.route('/api/favorites', methods=['POST'])
def add_favorite_route():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    question = data.get('question', '').strip()
    answer = data.get('answer', '').strip()
    source = data.get('source', '')
    url = data.get('url', '')
    
    if not question or not answer:
        return jsonify({"error": "Question and answer are required"}), 400
    
    user_id = session['user_id']
    try:
        success = add_favorite(user_id, question, answer, source, url)
        if success:
            return jsonify({"message": "Added to favorites successfully!"}), 201
        else:
            return jsonify({"error": "Already in favorites"}), 409
    except Exception as e:
        logger.error(f"Add favorite error: {e}")
        return jsonify({"error": "Failed to add favorite"}), 500

@app.route('/api/favorites', methods=['DELETE'])
def remove_favorite_route():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    question = data.get('question', '').strip()
    if not question:
        return jsonify({"error": "Question is required"}), 400
    
    user_id = session['user_id']
    try:
        success = remove_favorite(user_id, question)
        if success:
            return jsonify({"message": "Removed from favorites"}), 200
        else:
            return jsonify({"error": "Favorite not found"}), 404
    except Exception as e:
        logger.error(f"Remove favorite error: {e}")
        return jsonify({"error": "Failed to remove favorite"}), 500

# Search history routes
@app.route('/api/search-history', methods=['GET'])
def get_search_history():
    if 'user_id' not in session or not session.get('logged_in'):
        return jsonify({"error": "Authentication required"}), 401
    
    user_id = session['user_id']
    try:
        history = get_user_search_history(user_id)
        history_list = [
            {
                "query": item['query'],
                "results_count": item['results_count'],
                "search_type": item['search_type'],
                "timestamp": item['timestamp']
            }
            for item in history
        ]
        return jsonify(history_list), 200
    except Exception as e:
        logger.error(f"Get search history error: {e}")
        return jsonify({"error": "Failed to get search history"}), 500

def initialize_search_engine():
    """Initialize the global search engine with data loading and indexing."""
    global global_search_engine
    
    if global_search_engine is not None:
        return global_search_engine
    
    print("🔄 Initializing search engine...")
    search_engine = IslamicSearchEngine()
    
    try:
       base_dir = Path(__file__).resolve().parent
        # Try multiple possible paths for the data file
       possible_paths = [
        os.path.join(base_dir, '..', 'scarp', 'combined_data.json'),      # if in /scarp
        os.path.join(base_dir, 'scarp', 'combined_data.json'),            # fallback
        os.path.join(base_dir, 'combined_data.json')                      # root (just in case)
    ]
        
    documents = None
        for data_path in possible_paths:
            if os.path.exists(data_path):
                with open(data_path, 'r', encoding='utf-8') as file:
                    documents = json.load(file)
                print(f"✅ Loaded data from: {data_path}")
                break
        
        if not documents:
            print("❌ Data file not found in any location")
            return None
            
        # Load and index documents once
        search_engine.load_documents(documents)
        global_search_engine = search_engine
        print("🚀 Search engine initialized and ready!")
        return global_search_engine
            
    except Exception as e:
        print(f"❌ Error initializing search engine: {str(e)}")
        return None

def get_trending_question_data(q_id):
    """Get detailed data for a specific trending question."""
    # Comprehensive trending questions responses with detailed answers
    trending_responses = {
        '1': {
            'question': 'لماذا خلق الله الشر والمعاناة؟',
            'answer': '''هذا من أعمق الأسئلة في الفلسفة الإسلامية والعقيدة. والحقيقة أن الله سبحانه وتعالى خلق الدنيا دار اختبار وابتلاء، كما قال تعالى: "الذي خلق الموت والحياة ليبلوكم أيكم أحسن عملاً". 

والشر في هذا السياق له عدة حِكم:

1. **الابتلاء والتمحيص**: المعاناة تكشف معدن الإنسان الحقيقي وتميز المؤمن الصابر من غيره
2. **التكفير عن الذنوب**: قال صلى الله عليه وسلم: "ما يصيب المسلم من نصب ولا وصب ولا هم ولا حزن ولا أذى ولا غم حتى الشوكة يشاكها إلا كفر الله بها من خطاياه"
3. **رفع الدرجات**: الصبر على البلاء يرفع درجات المؤمن في الآخرة
4. **تقدير النعم**: وجود الشر يجعلنا نقدر الخير ونشكر الله عليه
5. **الحكمة الإلهية**: ما نراه شراً قد يكون خيراً في علم الله، فعلمنا محدود وعلم الله محيط بكل شيء

والله تعالى عادل رحيم، لا يضع البلاء إلا بحكمة، ولا يحمل نفساً إلا وسعها.''',
            'source': 'القرآن الكريم والسنة النبوية - تفسير ابن كثير'
        },
        '2': {
            'question': 'لماذا يعاقب الله الكافرين بالنار؟',
            'answer': '''هذا السؤال يتعلق بالعدالة الإلهية المطلقة. والجواب له عدة جوانب مهمة:

**1. العدالة المطلقة**: الله تعالى عادل لا يظلم أحداً، قال سبحانه: "وما ربك بظلام للعبيد". فالعقاب جزاء عادل لمن اختار الكفر بعد وصول الحجة إليه.

**2. إقامة الحجة**: الله أرسل الرسل وأنزل الكتب وأقام الأدلة الواضحة، فمن كفر بعد ذلك فقد اختار طريقه بإرادته الحرة.

**3. عدم المساواة بين المؤمن والكافر**: قال تعالى: "أفنجعل المسلمين كالمجرمين، ما لكم كيف تحكمون؟" فالعدالة تقتضي عدم المساواة بين من آمن وعمل صالحاً ومن كفر وأفسد.

**4. الله غني عن العذاب**: الله لا ينتفع من تعذيب أحد، ولكنه يضع كل شيء في موضعه العدل.

**5. الرحمة سبقت الغضب**: رحمة الله واسعة، وهو سبحانه يقبل التوبة ما دام العبد حياً، والنار عقاب لمن أصر على الكفر حتى الموت.

فالنار ليست ظلماً، بل عدل إلهي محض.''',
            'source': 'التفسير والعقيدة - تفسير القرطبي والطبري'
        },
        '3': {
            'question': 'لماذا لا نرى الله؟',
            'answer': '''هذا سؤال عميق يتعلق بطبيعة الإله وحكمة الخلق:

**1. طبيعة الله المتعالية**: الله سبحانه وتعالى منزه عن أن يُحاط به أو يُدرك بالحواس المحدودة. قال تعالى: "لا تدركه الأبصار وهو يدرك الأبصار وهو اللطيف الخبير".

**2. عدم قدرة البشر على رؤيته في الدنيا**: عندما طلب موسى عليه السلام رؤية الله، قال له الله: "لن تراني ولكن انظر إلى الجبل فإن استقر مكانه فسوف تراني"، فلما تجلى الله للجبل جعله دكاً وخر موسى صعقاً.

**3. حكمة الإيمان بالغيب**: الدنيا دار اختبار يقوم على الإيمان بالغيب. قال تعالى: "الذين يؤمنون بالغيب". لو رأينا الله لانتفى الاختبار والابتلاء.

**4. وعد الرؤية في الآخرة**: الله وعد المؤمنين برؤيته في الجنة، قال تعالى: "وجوه يومئذ ناضرة إلى ربها ناظرة".

**5. الأدلة على وجوده واضحة**: عدم الرؤية لا يعني عدم الوجود، فهناك أدلة كثيرة على وجود الله في الكون والفطرة والعقل.

فالله محجوب عن الأبصار في الدنيا حكمة ورحمة بنا.''',
            'source': 'العقيدة الإسلامية - كتب التوحيد والعقيدة'
        },
        '4': {
            'question': 'ما هي أركان الإسلام؟',
            'answer': '''أركان الإسلام خمسة أساسية، وهي الأسس التي يقوم عليها الدين الإسلامي، كما جاء في الحديث النبوي الشريف عن ابن عمر رضي الله عنهما:

**1. الشهادتان**: شهادة أن لا إله إلا الله وأن محمداً رسول الله
   - هي أساس الدخول في الإسلام
   - تتضمن التوحيد والإيمان بالرسالة المحمدية

**2. إقام الصلاة**: الصلوات الخمس المفروضة
   - عماد الدين وصلة العبد بربه
   - تؤدى في أوقات محددة كل يوم

**3. إيتاء الزكاة**: إخراج المال المفروض على من ملك النصاب
   - تطهير للمال والنفس
   - حق معلوم للفقراء والمحتاجين

**4. صوم رمضان**: الامتناع عن الطعام والشراب والمفطرات من الفجر حتى المغرب
   - تربية للنفس على التقوى والصبر
   - يوحد المسلمين في عبادة واحدة

**5. حج البيت الحرام**: لمن استطاع إليه سبيلاً
   - رحلة إيمانية عظيمة إلى بيت الله الحرام
   - يؤدى مرة واحدة في العمر للقادر

هذه الأركان تشكل الإطار العملي للحياة الإسلامية.''',
            'source': 'صحيح البخاري ومسلم - الحديث النبوي الشريف'
        },
        '5': {
            'question': 'كيفية أداء الصلاة؟',
            'answer': '''الصلاة عماد الدين وثاني أركان الإسلام، وهي فريضة على كل مسلم بالغ عاقل. إليك الطريقة الصحيحة لأداء الصلاة:

**1. الطهارة والوضوء**:
   - الوضوء شرط لصحة الصلاة
   - يشمل غسل الوجه واليدين ومسح الرأس وغسل القدمين

**2. استقبال القبلة**:
   - التوجه نحو الكعبة المشرفة
   - القيام في مكان طاهر

**3. النية**:
   - استحضار نية الصلاة في القلب
   - تحديد نوع الصلاة (فجر، ظهر، عصر، مغرب، عشاء)

**4. تكبيرة الإحرام**:
   - "الله أكبر" مع رفع اليدين
   - بداية دخول الإنسان في الصلاة

**5. القيام وقراءة الفاتحة**:
   - قراءة سورة الفاتحة (ركن أساسي)
   - قراءة سورة قصيرة أو آيات من القرآن

**6. الركوع**:
   - الانحناء مع وضع اليدين على الركبتين
   - قول "سبحان ربي العظيم" ثلاث مرات

**7. الرفع من الركوع**:
   - "سمع الله لمن حمده، ربنا ولك الحمد"

**8. السجود**:
   - السجود على سبعة أعظم (الجبهة، الأنف، الكفين، الركبتين، القدمين)
   - "سبحان ربي الأعلى" ثلاث مرات، مرتين في كل ركعة

**9. التشهد والسلام**:
   - في الركعة الأخيرة: التشهد والصلاة على النبي
   - الخروج من الصلاة بـ"السلام عليكم ورحمة الله" يميناً وشمالاً

هذه هي الأركان الأساسية للصلاة الصحيحة.''',
            'source': 'كتب الفقه الإسلامي - فقه العبادات'
        },
        '6': {
            'question': 'ما حكم الزكاة ومقدارها؟',
            'answer': '''الزكاة ثالث أركان الإسلام وهي فريضة محكمة في كتاب الله وسنة رسوله:

**حكم الزكاة**:
   - فرض عين على كل مسلم بالغ عاقل ملك النصاب
   - تسقط عمن لم يملك النصاب أو كان مديناً

**شروط وجوب الزكاة**:
   1. الإسلام
   2. البلوغ والعقل
   3. الحرية
   4. ملك النصاب
   5. مرور الحول (عام كامل) إلا زكاة الزروع والثمار

**أنصبة ومقادير الزكاة**:

**المال النقدي**: 2.5% من المال الذي بلغ النصاب ومر عليه الحول

**الذهب**: النصاب 85 جراماً، المقدار 2.5%

**الفضة**: النصاب 595 جراماً، المقدار 2.5%

**التجارة**: 2.5% من قيمة البضائع

**الزروع والثمار**: 
   - 10% إذا سُقيت بماء المطر أو الأنهار
   - 5% إذا سُقيت بالآلات والري المكلف

**الأنعام (الإبل والبقر والغنم)**: لها نصب ومقادير خاصة

**مصارف الزكاة الثمانية** (كما في القرآن):
   1. الفقراء  2. المساكين  3. العاملون عليها  4. المؤلفة قلوبهم
   5. في الرقاب  6. الغارمون  7. في سبيل الله  8. ابن السبيل

الزكاة تطهر المال وتنميه وتحقق العدالة الاجتماعية.''',
            'source': 'الفقه الإسلامي - كتاب الزكاة'
        },
        '7': {
            'question': 'شروط وأحكام الحج؟',
            'answer': '''الحج خامس أركان الإسلام وهو فريضة العمر على من استطاع إليه سبيلاً:

**شروط وجوب الحج**:
   1. **الإسلام**: لا يجب على غير المسلم
   2. **التكليف**: البلوغ والعقل
   3. **الحرية**: لا يجب على العبد
   4. **الاستطاعة**: المالية والبدنية
   5. **أمن الطريق**: سلامة طريق السفر
   6. **وجود المحرم للمرأة**: أو الرفقة المأمونة

**أركان الحج الأربعة**:
   1. **الإحرام**: النية ولبس ثياب الإحرام
   2. **الوقوف بعرفة**: يوم 9 ذي الحجة
   3. **طواف الإفاضة**: بعد النزول من عرفة
   4. **السعي بين الصفا والمروة**: سبعة أشواط

**واجبات الحج**:
   1. الإحرام من الميقات
   2. المبيت بمزدلفة
   3. رمي الجمرات
   4. المبيت بمنى ليالي التشريق
   5. طواف الوداع
   6. الحلق أو التقصير

**مناسك الحج بالترتيب**:
   - الإحرام من الميقات
   - دخول مكة والطواف والسعي (للمتمتع)
   - التوجه إلى منى يوم 8 ذي الحجة
   - الوقوف بعرفة يوم 9
   - المبيت بمزدلفة
   - رمي جمرة العقبة يوم 10
   - النحر والحلق
   - طواف الإفاضة والسعي
   - المبيت بمنى ورمي الجمرات أيام التشريق
   - طواف الوداع

**أنواع الحج**:
   1. **التمتع**: عمرة ثم حج
   2. **القران**: عمرة وحج معاً
   3. **الإفراد**: حج فقط

الحج رحلة إيمانية عظيمة تطهر النفس وتوحد المسلمين.''',
            'source': 'مناسك الحج - الفقه الإسلامي'
        },
        '8': {
            'question': 'أحكام الصيام في رمضان؟',
            'answer': '''صيام رمضان رابع أركان الإسلام وهو فريضة على كل مسلم:

**تعريف الصيام**:
   الإمساك عن المفطرات من طلوع الفجر الصادق إلى غروب الشمس بنية التعبد لله.

**شروط وجوب الصيام**:
   1. الإسلام
   2. التكليف (البلوغ والعقل)
   3. القدرة على الصيام
   4. الإقامة (غير المسافر)
   5. السلامة من الموانع (الحيض والنفاس للنساء)

**أركان الصيام**:
   1. **النية**: تُبيت من الليل لصيام الفرض
   2. **الإمساك عن المفطرات**: من الفجر للمغرب

**المفطرات**:
   1. الأكل والشرب عمداً
   2. الجماع
   3. إنزال المني بشهوة
   4. الحيض والنفاس
   5. القيء عمداً
   6. الحجامة (على رأي بعض العلماء)

**مستحبات الصيام**:
   - تعجيل الفطر عند غروب الشمس
   - تأخير السحور
   - الدعاء عند الإفطار
   - الإكثار من قراءة القرآن
   - الإكثار من الذكر والتسبيح
   - الجود والصدقة
   - قيام الليل والتراويح

**من يرخص له الإفطار**:
   1. المريض الذي يتضرر بالصوم
   2. المسافر سفراً يُقصر فيه الصلاة
   3. الحامل والمرضع إذا خافتا على نفسيهما أو ولديهما
   4. الشيخ الكبير والمريض مرضاً مزمناً
   5. من اضطر للإفطار لإنقاذ معصوم

**القضاء والفدية**:
   - القضاء: واجب على من أفطر لعذر شرعي
   - الفدية: على العاجز عن القضاء (إطعام مسكين عن كل يوم)
   - الكفارة: على من أفطر بجماع (عتق رقبة أو صيام شهرين أو إطعام 60 مسكيناً)

**فوائد الصيام**:
   - تقوى الله وتزكية النفس
   - الشعور مع الفقراء والمحتاجين
   - تدريب الإرادة على ترك المباحات
   - الفوائد الصحية للجسم

رمضان شهر الرحمة والمغفرة والعتق من النار.''',
            'source': 'أحكام الصيام - الفقه الإسلامي'
        }
    }
    
    if q_id and q_id in trending_responses:
        return jsonify([trending_responses[q_id]])
    else:
        return jsonify({"error": "Question not found"}), 404

@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query', '')
    if not query:
        return jsonify({"error": "Query parameter is required"}), 400
    
    # Use the global search engine instance
    search_engine = global_search_engine
    if not search_engine:
        return jsonify({"error": "Search engine not initialized"}), 500
    
    results = search_engine.search(query)
    
    # Track search history for logged-in users
    if 'user_id' in session and session.get('logged_in'):
        try:
            add_search_history(session['user_id'], query, len(results), 'basic')
        except Exception as e:
            logger.warning(f"Failed to track search history: {e}")
    
    if results:
        return jsonify(results)
    else:
        return jsonify({"message": "No results found"}), 200

@app.route('/advanced-search', methods=['GET'])
def advanced_search():
    query = request.args.get('query', '')
    field = request.args.get('field', 'all')
    source = request.args.get('source', 'all')
    search_type = request.args.get('type', 'contains')
    
    if not query:
        return jsonify({"error": "Query parameter is required"}), 400
    
    # Use the global search engine instance
    search_engine = global_search_engine
    if not search_engine:
        return jsonify({"error": "Search engine not initialized"}), 500
    
    results = search_engine.advanced_search(query, field, source, search_type)
    
    # Track search history for logged-in users
    if 'user_id' in session and session.get('logged_in'):
        try:
            add_search_history(session['user_id'], query, len(results), 'advanced', field, source)
        except Exception as e:
            logger.warning(f"Failed to track advanced search history: {e}")
    
    return jsonify(results)

init_database()
initialize_search_engine()

# Only run Flask's local server when NOT on Vercel
if __name__ == '__main__':
    logger.info('🎯 Yaqeen Islamic Search App starting up...')
    print("\n" + "="*50)
    print("🕌 Yaqeen Islamic Search Application")
    print("🚀 Server starting at: http://127.0.0.1:5000")
    print("📚 Enhanced with SQLite database and advanced search")
    print("="*50 + "\n")
    
  
