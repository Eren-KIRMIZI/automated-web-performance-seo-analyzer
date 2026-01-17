from flask import Flask, render_template, request, jsonify
import validators
from config import Config
from analyzers.performance import PerformanceAnalyzer
from analyzers.seo import SEOAnalyzer
from analyzers.accessibility import AccessibilityAnalyzer
from analyzers.security import SecurityAnalyzer
from utils.helpers import calculate_overall_score, format_url

app = Flask(__name__)
app.config.from_object(Config)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        
        # URL validasyonu
        if not url:
            return jsonify({'error': 'URL gereklidir'}), 400
        
        url = format_url(url)
        
        if not validators.url(url):
            return jsonify({'error': 'Geçersiz URL formatı'}), 400
        
        # Analyzer'ları başlat
        perf_analyzer = PerformanceAnalyzer(url)
        seo_analyzer = SEOAnalyzer(url)
        access_analyzer = AccessibilityAnalyzer(url)
        security_analyzer = SecurityAnalyzer(url)
        
        # Analizleri çalıştır
        performance_results = perf_analyzer.analyze()
        seo_results = seo_analyzer.analyze()
        accessibility_results = access_analyzer.analyze()
        security_results = security_analyzer.analyze()
        
        # Genel skoru hesapla
        overall_score = calculate_overall_score(
            performance_results.get('score', 0),
            seo_results.get('score', 0),
            accessibility_results.get('score', 0),
            security_results.get('score', 0)
        )
        
        # Sonuçları birleştir
        results = {
            'url': url,
            'overall_score': overall_score,
            'performance': performance_results,
            'seo': seo_results,
            'accessibility': accessibility_results,
            'security': security_results,
            'timestamp': perf_analyzer.timestamp
        }
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': f'Analiz hatası: {str(e)}'}), 500

@app.route('/results')
def results():
    return render_template('results.html')

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Sayfa bulunamadı'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Sunucu hatası'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)