// Enhanced Answer Search Functionality
class AnswerSearchEngine {
    constructor() {
        this.cache = new Map();
        this.searchHistory = [];
        this.maxCacheSize = 100;
        this.maxHistorySize = 50;
    }

    // Initialize the search engine
    init() {
        this.loadSearchHistory();
        this.setupEventListeners();
        console.log('✅ Answer Search Engine initialized');
    }

    // Load search history from localStorage
    loadSearchHistory() {
        const history = localStorage.getItem('answerSearchHistory');
        if (history) {
            this.searchHistory = JSON.parse(history);
        }
    }

    // Save search history to localStorage
    saveSearchHistory() {
        if (this.searchHistory.length > this.maxHistorySize) {
            this.searchHistory = this.searchHistory.slice(-this.maxHistorySize);
        }
        localStorage.setItem('answerSearchHistory', JSON.stringify(this.searchHistory));
    }

    // Add search to history
    addToHistory(query, results) {
        const historyItem = {
            query: query,
            resultCount: results.length,
            timestamp: new Date().toISOString(),
            topResult: results.length > 0 ? results[0]['main question'] : null
        };

        // Remove duplicate if exists
        this.searchHistory = this.searchHistory.filter(item => item.query !== query);
        this.searchHistory.push(historyItem);
        this.saveSearchHistory();
    }

    // Enhanced search with caching
    async performEnhancedSearch(query) {
        // Check cache first
        if (this.cache.has(query)) {
            console.log('🎯 Cache hit for query:', query);
            return this.cache.get(query);
        }

        try {
            const response = await fetch(`/search?query=${encodeURIComponent(query)}`);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }

            const results = await response.json();

            // Cache the results
            this.cacheResults(query, results);

            // Add to history
            this.addToHistory(query, results);

            return results;
        } catch (error) {
            console.error('Search error:', error);
            throw error;
        }
    }

    // Cache search results
    cacheResults(query, results) {
        // Clear old cache entries if limit exceeded
        if (this.cache.size >= this.maxCacheSize) {
            const firstKey = this.cache.keys().next().value;
            this.cache.delete(firstKey);
        }

        this.cache.set(query, results);
        console.log(`💾 Cached results for query: ${query}`);
    }

    // Get search suggestions based on history
    getSearchSuggestions(query) {
        if (!query || query.length < 2) return [];

        return this.searchHistory
            .filter(item => item.query.includes(query))
            .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
            .slice(0, 5)
            .map(item => item.query);
    }

    // Advanced result filtering and ranking
    enhanceResults(results, query) {
        return results.map(result => {
            // Calculate enhanced score based on query relevance
            const enhancedScore = this.calculateEnhancedScore(result, query);
            return {
                ...result,
                enhancedScore,
                relevanceIndicators: this.getRelevanceIndicators(result, query)
            };
        }).sort((a, b) => b.enhancedScore - a.enhancedScore);
    }

    // Calculate enhanced scoring
    calculateEnhancedScore(result, query) {
        let score = result.score || 0;
        
        // Boost score for exact matches in main question
        if (result['main question'] && result['main question'].includes(query)) {
            score += 10;
        }

        // Boost score for matches in answer summary
        if (result['answer summary'] && result['answer summary'].includes(query)) {
            score += 5;
        }

        // Boost score for recent or popular sources
        const source = result.source || '';
        if (['Bayanelislam', 'IslamOnline'].includes(source)) {
            score += 2;
        }

        return score;
    }

    // Get relevance indicators for UI display
    getRelevanceIndicators(result, query) {
        const indicators = [];
        
        if (result['main question'] && result['main question'].includes(query)) {
            indicators.push('عنوان مطابق');
        }
        
        if (result['answer summary'] && result['answer summary'].includes(query)) {
            indicators.push('ملخص مطابق');
        }

        if (result.source && ['Bayanelislam', 'IslamOnline'].includes(result.source)) {
            indicators.push('مصدر موثوق');
        }

        return indicators;
    }

    // Setup event listeners for enhanced functionality
    setupEventListeners() {
        // Search input autocomplete
        const searchInput = document.getElementById('search-input');
        if (searchInput) {
            this.setupAutocomplete(searchInput);
        }

        // Advanced search button
        this.addAdvancedSearchButton();
    }

    // Setup autocomplete functionality
    setupAutocomplete(searchInput) {
        let timeoutId;
        
        searchInput.addEventListener('input', (e) => {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => {
                const suggestions = this.getSearchSuggestions(e.target.value);
                this.showSuggestions(suggestions);
            }, 300);
        });
    }

    // Show search suggestions
    showSuggestions(suggestions) {
        // Remove existing suggestions
        const existingSuggestions = document.getElementById('search-suggestions');
        if (existingSuggestions) {
            existingSuggestions.remove();
        }

        if (suggestions.length === 0) return;

        const suggestionBox = document.createElement('div');
        suggestionBox.id = 'search-suggestions';
        suggestionBox.className = 'search-suggestions';
        suggestionBox.style.cssText = `
            position: absolute;
            top: 100%;
            left: 0;
            right: 0;
            background: white;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            z-index: 1000;
            max-height: 200px;
            overflow-y: auto;
        `;

        suggestions.forEach(suggestion => {
            const suggestionItem = document.createElement('div');
            suggestionItem.className = 'suggestion-item';
            suggestionItem.textContent = suggestion;
            suggestionItem.style.cssText = `
                padding: 10px;
                cursor: pointer;
                border-bottom: 1px solid #eee;
                transition: background-color 0.2s;
            `;

            suggestionItem.addEventListener('mouseenter', () => {
                suggestionItem.style.backgroundColor = '#f0f0f0';
            });

            suggestionItem.addEventListener('mouseleave', () => {
                suggestionItem.style.backgroundColor = 'transparent';
            });

            suggestionItem.addEventListener('click', () => {
                document.getElementById('search-input').value = suggestion;
                suggestionBox.remove();
                // Trigger search
                document.getElementById('search-button').click();
            });

            suggestionBox.appendChild(suggestionItem);
        });

        // Position the suggestions box
        const searchContainer = document.querySelector('.search-container');
        if (searchContainer) {
            searchContainer.style.position = 'relative';
            searchContainer.appendChild(suggestionBox);
        }
    }

    // Add advanced search button
    addAdvancedSearchButton() {
        const searchButton = document.getElementById('search-button');
        if (!searchButton) return;

        const advancedBtn = document.createElement('button');
        advancedBtn.textContent = 'بحث متقدم';
        advancedBtn.className = 'advanced-search-btn';
        advancedBtn.style.cssText = `
            margin-right: 10px;
            padding: 10px 20px;
            background: #2196F3;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            transition: background-color 0.3s;
        `;

        advancedBtn.addEventListener('click', () => {
            this.showAdvancedSearchModal();
        });

        searchButton.parentNode.insertBefore(advancedBtn, searchButton.nextSibling);
    }

    // Show advanced search modal
    showAdvancedSearchModal() {
        const modal = document.createElement('div');
        modal.className = 'advanced-search-modal';
        modal.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            display: flex;
            justify-content: center;
            align-items: center;
            z-index: 2000;
        `;

        const modalContent = document.createElement('div');
        modalContent.style.cssText = `
            background: white;
            padding: 30px;
            border-radius: 8px;
            width: 90%;
            max-width: 600px;
            max-height: 80%;
            overflow-y: auto;
            direction: rtl;
        `;

        modalContent.innerHTML = `
            <h2 style="margin-top: 0;">البحث المتقدم</h2>
            
            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px;">البحث في:</label>
                <select id="search-field" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                    <option value="all">جميع الحقول</option>
                    <option value="main question">السؤال الرئيسي</option>
                    <option value="answer detailed">الإجابة التفصيلية</option>
                    <option value="answer summary">ملخص الإجابة</option>
                </select>
            </div>

            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px;">المصدر:</label>
                <select id="search-source" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                    <option value="all">جميع المصادر</option>
                    <option value="Bayanelislam">بيان الإسلام</option>
                    <option value="IslamOnline">إسلام أون لاين</option>
                    <option value="Unknown">مصادر أخرى</option>
                </select>
            </div>

            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px;">نوع البحث:</label>
                <select id="search-type" style="width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px;">
                    <option value="contains">يحتوي على</option>
                    <option value="exact">مطابق تماماً</option>
                    <option value="similar">مشابه</option>
                </select>
            </div>

            <div style="text-align: center; margin-top: 30px;">
                <button id="perform-advanced-search" style="background: #4CAF50; color: white; border: none; padding: 12px 30px; border-radius: 4px; cursor: pointer; margin-left: 10px;">تنفيذ البحث</button>
                <button id="close-advanced-search" style="background: #f44336; color: white; border: none; padding: 12px 30px; border-radius: 4px; cursor: pointer;">إلغاء</button>
            </div>
        `;

        modal.appendChild(modalContent);
        document.body.appendChild(modal);

        // Event listeners for modal
        document.getElementById('close-advanced-search').addEventListener('click', () => {
            document.body.removeChild(modal);
        });

        document.getElementById('perform-advanced-search').addEventListener('click', () => {
            const query = document.getElementById('search-input').value;
            const field = document.getElementById('search-field').value;
            const source = document.getElementById('search-source').value;
            const type = document.getElementById('search-type').value;

            this.performAdvancedSearch(query, { field, source, type });
            document.body.removeChild(modal);
        });

        // Close modal when clicking outside
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                document.body.removeChild(modal);
            }
        });
    }

    // Perform advanced search
    async performAdvancedSearch(query, options) {
        try {
            const searchParams = new URLSearchParams({
                query: query,
                field: options.field,
                source: options.source,
                type: options.type
            });

            const response = await fetch(`/advanced-search?${searchParams}`);
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            const results = await response.json();
            
            // Display results with advanced search indicators
            this.displayAdvancedResults(results, options);
            
        } catch (error) {
            console.error('Advanced search error:', error);
            const answerContainer = document.getElementById('answer-container');
            if (answerContainer) {
                answerContainer.innerHTML = `<p>❌ خطأ في البحث المتقدم: ${error.message}</p>`;
            }
        }
    }

    // Display advanced search results
    displayAdvancedResults(results, options) {
        const answerContainer = document.getElementById('answer-container');
        if (!answerContainer) return;

        let html = `
            <div class="advanced-search-info" style="background: #e3f2fd; padding: 15px; margin-bottom: 20px; border-radius: 4px;">
                <h3>🔍 نتائج البحث المتقدم</h3>
                <p><strong>البحث في:</strong> ${this.getFieldName(options.field)}</p>
                <p><strong>المصدر:</strong> ${this.getSourceName(options.source)}</p>
                <p><strong>نوع البحث:</strong> ${this.getTypeName(options.type)}</p>
                <p><strong>عدد النتائج:</strong> ${results.length}</p>
            </div>
        `;

        if (results.length > 0) {
            html += '<div class="search-results">';
            
            results.forEach((result, index) => {
                html += this.formatAdvancedResult(result, index, options);
            });
            
            html += '</div>';
        } else {
            html += '<p>❌ لم يتم العثور على نتائج للبحث المتقدم.</p>';
        }

        answerContainer.innerHTML = html;
    }

    // Format advanced search result
    formatAdvancedResult(result, index, options) {
        const mainQuestion = result["main question"] || "لا يوجد عنوان";
        const answerDetailed = result["answer detailed"] || "لا توجد إجابة تفصيلية";
        const answerSummary = result["answer summary"] || "";
        const source = result["source"] || "مصدر غير معروف";
        const score = result["score"] ? result["score"].toFixed(1) : "N/A";

        return `
            <div class="answer-box advanced-result-${index}" style="margin-bottom: 25px; border-left: 4px solid #2196F3; background: #fafafa;">
                <div class="result-header" style="background: #f0f8ff; padding: 15px; margin-bottom: 10px;">
                    <h3 style="margin: 0; color: #1976D2;">${mainQuestion}</h3>
                    <div style="margin-top: 8px;">
                        <span style="background: #4CAF50; color: white; padding: 3px 8px; border-radius: 12px; font-size: 12px; margin-left: 8px;">
                            المصدر: ${source}
                        </span>
                        <span style="background: #FF9800; color: white; padding: 3px 8px; border-radius: 12px; font-size: 12px;">
                            النقاط: ${score}
                        </span>
                    </div>
                </div>
                <div class="result-content" style="padding: 15px;">
                    ${answerSummary ? `<div style="background: #e8f5e8; padding: 10px; border-radius: 4px; margin-bottom: 15px;"><strong>الملخص:</strong> ${answerSummary}</div>` : ''}
                    <div class="answer-text" style="line-height: 1.8; color: #333;">${answerDetailed.substring(0, 300)}...</div>
                    <div class="result-actions" style="margin-top: 20px; padding-top: 15px; border-top: 1px solid #ddd;">
                        <button onclick="window.addFavoriteResult('${mainQuestion.replace(/'/g, "\\'")}', '${answerDetailed.replace(/'/g, "\\'")}');" 
                            style="background: #FF9800; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; margin-left: 10px;">
                            ⭐ إضافة للمفضلة
                        </button>
                        <button onclick="window.toggleAnswer(${index})" 
                            style="background: #2196F3; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer;">
                            📖 عرض الإجابة كاملة
                        </button>
                    </div>
                </div>
                <div class="full-answer-${index}" style="display: none; padding: 15px; background: #f9f9f9; border-top: 1px solid #ddd;">
                    <h4 style="color: #1976D2; margin-bottom: 10px;">الإجابة الكاملة:</h4>
                    <div style="line-height: 1.8; color: #333;">${answerDetailed}</div>
                </div>
            </div>
        `;
    }

    // Helper methods for display names
    getFieldName(field) {
        const fieldNames = {
            'all': 'جميع الحقول',
            'main question': 'السؤال الرئيسي',
            'answer detailed': 'الإجابة التفصيلية',
            'answer summary': 'ملخص الإجابة'
        };
        return fieldNames[field] || field;
    }

    getSourceName(source) {
        const sourceNames = {
            'all': 'جميع المصادر',
            'Bayanelislam': 'بيان الإسلام',
            'IslamOnline': 'إسلام أون لاين',
            'Unknown': 'مصادر أخرى'
        };
        return sourceNames[source] || source;
    }

    getTypeName(type) {
        const typeNames = {
            'contains': 'يحتوي على',
            'exact': 'مطابق تماماً',
            'similar': 'مشابه'
        };
        return typeNames[type] || type;
    }
}

// Initialize the enhanced search engine when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    const answerSearchEngine = new AnswerSearchEngine();
    answerSearchEngine.init();
    
    // Make it globally accessible
    window.answerSearchEngine = answerSearchEngine;
});
