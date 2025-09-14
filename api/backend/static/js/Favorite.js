document.addEventListener('DOMContentLoaded', function() {
    // Get favorite questions from localStorage
    function getStoredFavorites() {
        const storedFavorites = localStorage.getItem('favoriteQuestions');
        return storedFavorites ? JSON.parse(storedFavorites) : [];
    }

    // Store favorite questions to localStorage
    function storeFavorites(favorites) {
        localStorage.setItem('favoriteQuestions', JSON.stringify(favorites));
    }

    // Get favorite questions
    let favoriteQuestions = getStoredFavorites();

    // Display favorite questions
    function displayFavorites(filteredQuestions) {
        const favoritesList = document.getElementById('favorites-list');
        if (!favoritesList) return;

        favoritesList.innerHTML = '';  
        if (filteredQuestions.length === 0) {
            favoritesList.innerHTML = "<p>لا توجد أسئلة مضافة للمفضلة.</p>";
            return;
        }

        filteredQuestions.forEach((item, index) => {
            const questionItem = document.createElement('div');
            questionItem.classList.add('favorites-item');
            
            const question = item.question || "سؤال بدون عنوان";
            const answer = item.answer || "";
            
            questionItem.innerHTML = `
                <div class="favorites-query">${question}</div>
                <div class="favorites-answer">${answer}</div>
                <div class="favorites-actions">
                    <button class="action-icon delete">×</button>
                </div>
            `;
            
            // Add click event for delete button
            const deleteBtn = questionItem.querySelector('.delete');
            if (deleteBtn) {
                deleteBtn.addEventListener('click', function() {
                    removeFavorite(index);
                });
            }
            
            favoritesList.appendChild(questionItem);
        });
    }

    // Filter favorites by period
    function filterFavorites(period) {
        let filteredQuestions;
        const today = new Date();
        const todayString = today.toISOString().split('T')[0]; 
        const monthAgo = new Date();
        monthAgo.setMonth(today.getMonth() - 1);
        const monthStartString = monthAgo.toISOString().split('T')[0]; 
        
        if (period === 'today') {
            filteredQuestions = favoriteQuestions.filter(item => item.addedOn === todayString);
        } else if (period === 'month') {
            filteredQuestions = favoriteQuestions.filter(item => 
                item.addedOn && item.addedOn >= monthStartString && item.addedOn <= todayString
            );
        } else {
            filteredQuestions = favoriteQuestions; 
        }

        displayFavorites(filteredQuestions);
    }

    // Add to favorites
    window.addFavorite = function(question, answer) {
        const todayString = new Date().toISOString().split('T')[0];
        
        // Check if already in favorites
        const existingIndex = favoriteQuestions.findIndex(item => item.question === question);
        
        if (existingIndex === -1) {
            // Add as new favorite
            const newFavorite = { 
                question: question, 
                answer: answer, 
                addedOn: todayString 
            };
            favoriteQuestions.push(newFavorite);
            storeFavorites(favoriteQuestions);
            
            // If we're on the favorites page, update the display
            const filterSelect = document.getElementById("filterSelect");
            if (filterSelect) {
                filterFavorites(filterSelect.value);
            }
            
            return true;
        }
        
        return false;
    };

    // Remove from favorites
    function removeFavorite(index) {
        favoriteQuestions.splice(index, 1);
        storeFavorites(favoriteQuestions);
        
        const filterSelect = document.getElementById("filterSelect");
        if (filterSelect) {
            filterFavorites(filterSelect.value);
        }
    }

    // Clear all favorites
    window.clearFavorites = function() {
        favoriteQuestions = [];
        storeFavorites(favoriteQuestions);
        
        const filterSelect = document.getElementById("filterSelect");
        if (filterSelect) {
            filterFavorites(filterSelect.value);
        }
    };

    // Set up filter change event
    const filterSelect = document.getElementById("filterSelect");
    if (filterSelect) {
        filterSelect.addEventListener('change', function() {
            filterFavorites(this.value);
        });
        
        // Initialize with default filter
        filterSelect.value = "today"; 
        filterFavorites("today");
    }
});