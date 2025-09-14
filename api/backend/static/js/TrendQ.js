// Trending Questions Data
const Data = {
    1: { 
        question: "لماذا خلق الله الشر والمعاناة؟", 
        answer: "الله خلق الدنيا دار اختبار، والشر جزء من الابتلاء ليميز المؤمن من غيره. فالشر ليس مقصوداً لذاته، بل هو وسيلة للتمحيص والاختبار، وقد تكون المعاناة سبباً في رفع درجات المؤمن وتكفير ذنوبه. كما أن وجود الشر يجعلنا نقدر الخير ونسعى له، فوجود الضد يظهر حسن الضد.",
        source: "https://bayanelislam.net/Suspicion.aspx?id=01-01-0001"
    },
    2: { 
        question: "لماذا يعاقب الله الكافرين بالنار؟", 
        answer: "الله عادل ورحيم، لكنه لا يساوي بين من آمن ومن كفر بعد بلوغ الحجة. فالعقاب جزاء عادل لمن كفر بالله واتبع هواه رغم أن الله أرسل الرسل وأنزل الكتب وأقام الأدلة. والله سبحانه حكيم لا يضع الشيء إلا في موضعه، فالجنة دار نعيمه والنار دار عقابه، وهو يحكم بالعدل بين عباده.",
        source: "https://bayanelislam.net/Suspicion.aspx?id=01-01-0002"
    },
    3: { 
        question: "لماذا لا نرى الله؟", 
        answer: "الله لا يشبه المخلوقات، ورؤيته في الدنيا غير ممكنة، لكنه وعد المؤمنين برؤيته في الآخرة. فالدنيا دار ابتلاء واختبار يقوم على الإيمان بالغيب، وقدرات الإنسان في الدنيا محدودة لا تستطيع رؤية الله تعالى. وقد طلب موسى عليه السلام رؤية الله فأجابه الله: 'لن تراني'، وأعلمه أن الجبل لو استقر مكانه فسوف يراه، فلما تجلى ربه للجبل جعله دكاً وخر موسى صعقاً.",
        source: "https://bayanelislam.net/Suspicion.aspx?id=01-01-0003"
    }
};

document.addEventListener("DOMContentLoaded", function() {
    // Get question ID from URL
    const params = new URLSearchParams(window.location.search);
    const questionId = params.get("q");
    
    // Get page elements
    const questionTitle = document.getElementById("question-title");
    const questionAnswer = document.getElementById("question-answer");
    const sourceLink = document.querySelector(".answer-container a");
    
    // Display question and answer
    if (Data[questionId]) {
        if (questionTitle) {
            questionTitle.innerText = Data[questionId].question;
        }
        
        if (questionAnswer) {
            questionAnswer.innerText = Data[questionId].answer;
        }
        
        if (sourceLink && Data[questionId].source) {
            sourceLink.href = Data[questionId].source;
            sourceLink.innerText = Data[questionId].source;
        }
    } else {
        if (questionTitle) {
            questionTitle.innerText = "السؤال غير موجود!";
        }
        
        if (questionAnswer) {
            questionAnswer.innerText = "الرجاء الرجوع للصفحة الرئيسية.";
        }
        
        if (sourceLink) {
            sourceLink.style.display = "none";
        }
    }
    
    // Add home button event listener
    const homeButton = document.querySelector(".home-icon");
    if (homeButton) {
        homeButton.addEventListener("click", function(e) {
            window.location.href = "alyaqeen.html";
        });
    }
});