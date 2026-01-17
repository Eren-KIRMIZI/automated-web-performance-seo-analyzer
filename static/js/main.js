document.addEventListener('DOMContentLoaded', function() {
    const urlInput = document.getElementById('urlInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const errorMessage = document.getElementById('errorMessage');
    const resultsContainer = document.getElementById('resultsContainer');

    analyzeBtn.addEventListener('click', analyzeWebsite);
    
    urlInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            analyzeWebsite();
        }
    });

    async function analyzeWebsite() {
        const url = urlInput.value.trim();
        
        if (!url) {
            showError('Lütfen bir URL girin');
            return;
        }

        hideError();
        resultsContainer.style.display = 'none';
        setLoading(true);

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ url: url })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Analiz hatası oluştu');
            }

            displayResults(data);
        } catch (error) {
            showError(error.message);
        } finally {
            setLoading(false);
        }
    }

    function displayResults(data) {
        resultsContainer.style.display = 'block';
        
        // Genel skor
        animateScore(data.overall_score);
        document.getElementById('analyzedUrl').textContent = data.url;
        document.getElementById('analyzeTime').textContent = `Analiz Zamanı: ${data.timestamp}`;
        
        // Performans
        displayCategoryScore('performance', data.performance);
        displayMetrics('performance', [
            `Yükleme Süresi: ${data.performance.load_time}s`,
            `Sayfa Boyutu: ${data.performance.page_size}`,
            `HTTP İstekleri: ${data.performance.http_requests}`,
            `Görseller: ${data.performance.resources.images}`,
            `Scripts: ${data.performance.resources.scripts}`
        ]);
        displaySuggestions('performance', data.performance.suggestions);
        
        // SEO
        displayCategoryScore('seo', data.seo);
        displayMetrics('seo', [
            `Title: ${data.seo.title.status === 'good' ? '✓' : '✗'} (${data.seo.title.length} karakter)`,
            `Description: ${data.seo.description.status === 'good' ? '✓' : '✗'} (${data.seo.description.length} karakter)`,
            `H1 Başlıkları: ${data.seo.headings.h1.count}`,
            `Alt Text: ${data.seo.images.alt_percentage}%`,
            `Toplam Link: ${data.seo.links.total}`
        ]);
        displaySuggestions('seo', data.seo.suggestions);
        
        // Erişilebilirlik
        displayCategoryScore('accessibility', data.accessibility);
        displayMetrics('accessibility', [
            `HTML Lang: ${data.accessibility.html_lang.exists ? '✓' : '✗'}`,
            `Form Labels: ${data.accessibility.form_labels.label_percentage}%`,
            `Alt Texts: ${data.accessibility.alt_texts.alt_percentage}%`,
            `Semantic HTML: ${data.accessibility.semantic_html.uses_semantic_html ? '✓' : '✗'}`,
            `Skip Links: ${data.accessibility.skip_links.exists ? '✓' : '✗'}`
        ]);
        displaySuggestions('accessibility', data.accessibility.suggestions);
        
        // Güvenlik
        displayCategoryScore('security', data.security);
        displayMetrics('security', [
            `HTTPS: ${data.security.https.enabled ? '✓' : '✗'}`,
            `SSL Sertifikası: ${data.security.ssl_certificate.valid ? '✓' : '✗'}`,
            `Güvenlik Headers: ${data.security.security_headers.total}/7`,
            `Mixed Content: ${data.security.mixed_content.found ? '✗' : '✓'}`,
            `Çerezler: ${data.security.cookies.total}`
        ]);
        displaySuggestions('security', data.security.suggestions);
        
        // Scroll to results
        resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function displayCategoryScore(category, data) {
        const scoreElement = document.getElementById(`${category}Score`);
        const progressElement = document.getElementById(`${category}Progress`);
        
        const score = data.score || 0;
        scoreElement.textContent = score;
        
        // Renk belirleme
        const color = getScoreColor(score);
        scoreElement.style.color = color;
        progressElement.style.background = color;
        
        // Progress bar animasyonu
        setTimeout(() => {
            progressElement.style.width = `${score}%`;
        }, 100);
    }

    function displayMetrics(category, metrics) {
        const metricsElement = document.getElementById(`${category}Metrics`);
        metricsElement.innerHTML = '';
        
        metrics.forEach(metric => {
            const li = document.createElement('li');
            li.textContent = metric;
            metricsElement.appendChild(li);
        });
    }

    function displaySuggestions(category, suggestions) {
        const suggestionsElement = document.getElementById(`${category}Suggestions`);
        suggestionsElement.innerHTML = '';
        
        suggestions.forEach(suggestion => {
            const li = document.createElement('li');
            li.textContent = suggestion;
            suggestionsElement.appendChild(li);
        });
    }

    function animateScore(targetScore) {
        const scoreText = document.getElementById('scoreText');
        const scoreGrade = document.getElementById('scoreGrade');
        const scoreCircle = document.getElementById('scoreCircle');
        
        const circumference = 2 * Math.PI * 90;
        const offset = circumference - (targetScore / 100) * circumference;
        
        // Renk ve harf notu
        const color = getScoreColor(targetScore);
        const grade = getScoreGrade(targetScore);
        
        scoreCircle.style.stroke = color;
        scoreGrade.style.fill = color;
        
        // Skor animasyonu
        let currentScore = 0;
        const duration = 2000;
        const increment = targetScore / (duration / 16);
        
        const animation = setInterval(() => {
            currentScore += increment;
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                clearInterval(animation);
            }
            
            scoreText.textContent = Math.round(currentScore);
            const currentOffset = circumference - (currentScore / 100) * circumference;
            scoreCircle.style.strokeDashoffset = currentOffset;
        }, 16);
        
        scoreGrade.textContent = grade;
    }

    function getScoreColor(score) {
        if (score >= 80) return '#22c55e';
        if (score >= 60) return '#eab308';
        return '#ef4444';
    }

    function getScoreGrade(score) {
        if (score >= 90) return 'A';
        if (score >= 80) return 'B';
        if (score >= 70) return 'C';
        if (score >= 60) return 'D';
        return 'F';
    }

    function setLoading(loading) {
        const btnText = analyzeBtn.querySelector('.btn-text');
        const btnLoader = analyzeBtn.querySelector('.btn-loader');
        
        if (loading) {
            btnText.style.display = 'none';
            btnLoader.style.display = 'block';
            analyzeBtn.disabled = true;
        } else {
            btnText.style.display = 'block';
            btnLoader.style.display = 'none';
            analyzeBtn.disabled = false;
        }
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }
});