document.addEventListener("DOMContentLoaded", function () {
    const searchInput = document.getElementById("search-input");
    const searchButton = document.getElementById("search-button");
    const answerContainer = document.getElementById("answer-container");
    const historyContainer = document.getElementById("history-container");

    let questionsData = [];

    // Load search data
    function loadSearchData() {
        fetch("/static/combined_dataset.json")
            .then(response => {
                if (!response.ok) {
                    throw new Error("Network response was not ok");
                }
                return response.json();
            })
            .then(data => {
                questionsData = data;
                console.log("✅ Search data loaded successfully", data.length);
            })
            .catch(error => {
                console.error("❌ فشل تحميل البيانات:", error);
                fetch("searchData.json")
                    .then(response => response.json())
                    .then(data => {
                        questionsData = data;
                        console.log("✅ Search data loaded from fallback", data.length);
                    })
                    .catch(err => console.error("❌ Failed to load fallback data:", err));
            });
    }

    loadSearchData();

    function getHistory() {
        return JSON.parse(localStorage.getItem("searchHistory")) || [];
    }

    function saveHistory(history) {
        localStorage.setItem("searchHistory", JSON.stringify(history));
    }

    function getFavorites() {
        return JSON.parse(localStorage.getItem("favoriteQuestions")) || [];
    }

    function saveFavorites(favorites) {
        localStorage.setItem("favoriteQuestions", JSON.stringify(favorites));
    }

    function updateHistoryDisplay() {
        if (!historyContainer) return;

        const history = getHistory();
        historyContainer.innerHTML = "";

        history.forEach(entry => {
            const historyItem = document.createElement("li");
            historyItem.classList.add("history-item");

            const questionContainer = document.createElement("div");
            questionContainer.classList.add("question-container");

            const questionText = document.createElement("span");
            questionText.textContent = entry.question;
            questionText.classList.add("clickable-question");
            questionText.addEventListener("click", function () {
                if (searchInput) {
                    searchInput.value = entry.question;
                    searchQuestion();
                }
            });

            const favoriteButton = document.createElement("button");
            favoriteButton.textContent = "⭐";
            favoriteButton.classList.add("favorite-btn");
            favoriteButton.addEventListener("click", function () {
                addFavorite(entry.question, entry.answer);
            });

            questionContainer.appendChild(questionText);
            questionContainer.appendChild(favoriteButton);

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "🗑️";
            deleteButton.classList.add("delete-btn");
            deleteButton.addEventListener("click", function () {
                deleteFromHistory(entry.question);
            });

            historyItem.appendChild(questionContainer);
            historyItem.appendChild(deleteButton);

            historyContainer.appendChild(historyItem);
        });
    }

    function deleteFromHistory(question) {
        let history = getHistory();
        history = history.filter(entry => entry.question !== question);
        saveHistory(history);
        updateHistoryDisplay();
    }

    function addToHistory(question, answer) {
        let history = getHistory();
        if (!history.some(q => q.question === question)) {
            history.push({
                question,
                answer,
                timestamp: new Date().toISOString()
            });
            saveHistory(history);
            updateHistoryDisplay();
        }
    }

    function addFavorite(question, answer) {
        let favorites = getFavorites();
        const today = new Date().toISOString().split('T')[0];

        if (!favorites.some(q => q.question === question)) {
            favorites.push({
                question,
                answer,
                addedOn: today
            });
            saveFavorites(favorites);
            alert("✅ تمت إضافة السؤال إلى المفضلة!");
        } else {
            alert("⚠️ السؤال موجود بالفعل في المفضلة.");
        }
    }

    function searchQuestion() {
        if (!searchInput || !answerContainer) return;

        const query = searchInput.value.trim();
        if (query === "") {
            answerContainer.innerHTML = "<p>يرجى إدخال سؤال للبحث.</p>";
            return;
        }

        if (questionsData.length === 0) {
            console.error("❌ No data loaded yet.");
            return;
        }

        performSearch(query);
    }

    function performSearch(query) {
        // Show loading message
        answerContainer.innerHTML = "<p>🔍 جارِ البحث...</p>";
        
        // Use Flask search endpoint
        fetch(`/search?query=${encodeURIComponent(query)}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                if (data && data.length > 0) {
                    displaySearchResults(data);
                } else if (data.message) {
                    answerContainer.innerHTML = `<p>❌ ${data.message}</p>`;
                } else {
                    answerContainer.innerHTML = "<p>❌ لم يتم العثور على نتائج للبحث.</p>";
                }
            })
            .catch(error => {
                console.error('Search error:', error);
                answerContainer.innerHTML = `<p>❌ حدث خطأ أثناء البحث: ${error.message}</p>`;
            });
    }
    
    function displaySearchResults(results) {
        let html = '<div class="search-results">';
        
        results.forEach((result, index) => {
            const mainQuestion = result["main question"] || "لا يوجد عنوان";
            const answerDetailed = result["answer detailed"] || "لا توجد إجابة تفصيلية";
            const answerSummary = result["answer summary"] || "";
            const source = result["source"] || "مصدر غير معروف";
            const score = result["score"] ? result["score"].toFixed(1) : "N/A";
            
            // Truncate long answers for display
            const shortAnswer = answerDetailed.length > 500 ? 
                answerDetailed.substring(0, 500) + "..." : answerDetailed;
            
            html += `
                <div class="answer-box result-${index}" style="margin-bottom: 20px; border-left: 3px solid #4CAF50;">
                    <div class="result-header" style="background: #f5f5f5; padding: 10px; margin-bottom: 10px;">
                        <h3 style="margin: 0; color: #333;">${mainQuestion}</h3>
                        <small style="color: #666;">المصدر: ${source} | النقاط: ${score}</small>
                    </div>
                    <div class="result-content" style="padding: 0 10px;">
                        ${answerSummary ? `<p style="font-weight: bold; color: #2196F3;">${answerSummary}</p>` : ''}
                        <div class="answer-text" style="line-height: 1.6;">${shortAnswer}</div>
                        <div class="result-actions" style="margin-top: 15px; padding-top: 10px; border-top: 1px solid #eee;">
                            <button class="save-favorite" onclick="addFavoriteResult('${mainQuestion.replace(/'/g, "\\'").replace(/"/g, '\\"')}', '${answerDetailed.replace(/'/g, "\\'").replace(/"/g, '\\"')}')" 
                                style="background: #FF9800; color: white; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer;">
                                ⭐ حفظ في المفضلة
                            </button>
                            <button class="expand-answer" onclick="toggleAnswer(${index})" 
                                style="background: #2196F3; color: white; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; margin-left: 10px;">
                                📖 عرض الإجابة كاملة
                            </button>
                        </div>
                    </div>
                    <div class="full-answer-${index}" style="display: none; padding: 10px; background: #f9f9f9; margin-top: 10px;">
                        <h4>الإجابة الكاملة:</h4>
                        <div style="line-height: 1.6;">${answerDetailed}</div>
                    </div>
                </div>
            `;
        });
        
        html += '</div>';
        answerContainer.innerHTML = html;
        
        // Add the first result to history
        if (results.length > 0) {
            const firstResult = results[0];
            addToHistory(firstResult["main question"], firstResult["answer detailed"]);
        }
    }
    
    // Helper function for favorite button
    window.addFavoriteResult = function(question, answer) {
        addFavorite(question, answer);
    };
    
    // Helper function to toggle full answer display
    window.toggleAnswer = function(index) {
        const fullAnswerDiv = document.querySelector(`.full-answer-${index}`);
        const button = document.querySelector(`.result-${index} .expand-answer`);
        
        if (fullAnswerDiv.style.display === 'none') {
            fullAnswerDiv.style.display = 'block';
            button.textContent = '📖 إخفاء الإجابة الكاملة';
        } else {
            fullAnswerDiv.style.display = 'none';
            button.textContent = '📖 عرض الإجابة كاملة';
        }
    };

    if (searchButton) {
        searchButton.addEventListener("click", searchQuestion);
    }

    if (searchInput) {
        searchInput.addEventListener("keypress", function (event) {
            if (event.key === "Enter") {
                searchQuestion();
            }
        });
    }

    updateHistoryDisplay();

    window.addFavorite = addFavorite;
});
