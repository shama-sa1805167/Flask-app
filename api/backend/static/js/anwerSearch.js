document.addEventListener("DOMContentLoaded", function () {
  const searchInput = document.getElementById("search-input");
  const answerContainer = document.getElementById("answer-container");
  const historyContainer = document.getElementById("history-container");

  // Declare searchButton only once
  const searchButton = document.getElementById("search-button");

  // Search history and favorites
  let questionsData = [
    { question: "لماذا خلق الله الشر والمعاناة؟", answer: "لأن الله يريد اختبار إيماننا." }
  ];

  // Fetch the question data from the backend
  function fetchData(query) {
    fetch(`/search?query=${encodeURIComponent(query)}`)
      .then((response) => {
        if (!response.ok) {
          throw new Error(`HTTP error! Status: ${response.status}`);
        }
        return response.json();
      })
      .then((data) => {
        questionsData = data;
        searchQuestion(query); // Call searchQuestion after data is fetched
      })
      .catch((error) => {
        console.error("فشل تحميل البيانات:", error);
        answerContainer.innerHTML = "<p>حدث خطأ في البحث. يرجى المحاولة مرة أخرى.</p>";
      });
  }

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

  // Display search history
  function updateHistoryDisplay() {
    const history = getHistory();
    historyContainer.innerHTML = "";

    history.forEach((entry) => {
      const historyItem = document.createElement("li");
      historyItem.classList.add("history-item");

      const questionContainer = document.createElement("div");
      questionContainer.classList.add("question-container");

      const questionText = document.createElement("span");
      questionText.textContent = entry.question;
      questionText.classList.add("clickable-question");
      questionText.addEventListener("click", function () {
        searchInput.value = entry.question;
        searchQuestion(entry.question);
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

  // Delete question from history
  function deleteFromHistory(question) {
    let history = getHistory();
    history = history.filter((entry) => entry.question !== question);
    saveHistory(history);
    updateHistoryDisplay();
  }

  // Add question to history
  function addToHistory(question, answer) {
    let history = getHistory();

    // Add if not already in history
    if (!history.some((q) => q.question === question)) {
      history.push({ 
        question, 
        answer,
        timestamp: new Date().toISOString()
      });
      saveHistory(history);
      updateHistoryDisplay();
    }
  }

  // Add question to favorites
  function addFavorite(question, answer) {
    let favorites = getFavorites();
    const today = new Date().toISOString().split('T')[0];

    if (!favorites.some((q) => q.question === question)) {
      favorites.push({ 
        question, 
        answer,
        addedOn: today
      });
      saveFavorites(favorites);
      alert("تمت إضافة السؤال إلى المفضلة!");
    } else {
      alert("السؤال موجود بالفعل في المفضلة.");
    }
  }

  // Search question in the data
  function searchQuestion(query = searchInput.value.trim()) {
    if (query === "") {
      answerContainer.innerHTML = "<p>يرجى إدخال سؤال للبحث.</p>";
      return;
    }

    console.log("Questions Data:", questionsData);
    console.log("Search Query:", query);

    const result = questionsData.find(q => 
      (q.question && q.question.includes(query)) || 
      (q["main question"] && q["main question"].includes(query)) || 
      (q["similar question"] && q["similar question"].includes(query))
    );

    console.log("Search Result:", result);

    if (result) {
      // Handle HTML special characters to prevent XSS
      const escapeHTML = (unsafe) => {
        return unsafe
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#039;");
      };

      // Use result fields if they exist, fall back to defaults
      const mainQuestion = result["main question"] || result.question || "سؤال";
      const similarQuestion = result["similar question"] || "";
      const question = result.question || mainQuestion;
      const detailedAnswer = result["answer detailed"] || result.answer || "لا توجد إجابة متاحة.";
      const summaryAnswer = result["answer summary"] || "";
      const finalAnswer = result["final answer"] || "";
      const url = result.URL || "";

      // Render answer with detailed fields
      answerContainer.innerHTML = `
              <div class="answer-box">
                  <h2>${escapeHTML(mainQuestion)}</h2>
                  ${similarQuestion ? `<p><strong>السؤال المشابه:</strong> ${escapeHTML(similarQuestion)}</p>` : ''}
                  <p><strong>السؤال:</strong> ${escapeHTML(question)}</p>
                  <p><strong>الجواب التفصيلي:</strong> ${escapeHTML(detailedAnswer)}</p>
                  ${summaryAnswer ? `<p><strong>الجواب الموجز:</strong> ${escapeHTML(summaryAnswer)}</p>` : ''}
                  ${finalAnswer ? `<p><strong>الجواب النهائي:</strong> ${escapeHTML(finalAnswer)}</p>` : ''}
                  ${url ? `<p><strong>المصدر:</strong> <a href="${escapeHTML(url)}" target="_blank">${escapeHTML(url)}</a></p>` : ''}
                  <button class="save-favorite">⭐ حفظ في المفضلة</button>
              </div>
          `;
          
      // Add click event for the favorite button
      const favButton = answerContainer.querySelector('.save-favorite');
      if (favButton) {
        favButton.addEventListener('click', function() {
          addFavorite(question, detailedAnswer);
        });
      }
      
      addToHistory(question, detailedAnswer);
    } else {
      answerContainer.innerHTML = "<p>لم يتم العثور على إجابة لهذا السؤال.</p>";
    }
  }

  // Initial display of history
  updateHistoryDisplay();

  // Search functionality
  if (searchButton) {
    searchButton.addEventListener("click", function () {
      const query = searchInput.value.trim();
      if (query) {
        fetch(`/search?query=${encodeURIComponent(query)}`)
          .then(response => response.json())
          .then(data => {
            if (data.error) {
              alert(data.error);
            } else {
              // Display full answer
              answerContainer.innerHTML = ""; // Clear previous results
              data.forEach(item => {
                const answerDiv = document.createElement("div");
                answerDiv.innerHTML = `
                  <h3>${item["main question"]}</h3>
                  <p>${item["answer detailed"]}</p>
                  <hr />
                `;
                answerContainer.appendChild(answerDiv);
              });
            }
          })
          .catch(error => console.error('Error fetching search results:', error));
      }
    });
  }

  // Search on Enter key press
  if (searchInput) {
    searchInput.addEventListener("keypress", function (event) {
      if (event.key === "Enter") {
        const query = searchInput.value.trim();
        if (query) {
          fetchData(query); // Fetch and search data from backend
        }
      }
    });
  }

  window.addFavorite = addFavorite;
});