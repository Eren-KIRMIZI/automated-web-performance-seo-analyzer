import requests
import time
from datetime import datetime
from bs4 import BeautifulSoup
from config import Config

class PerformanceAnalyzer:
    def __init__(self, url):
        self.url = url
        self.timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.headers = {'User-Agent': Config.USER_AGENT}
        
    def analyze(self):
        try:
            # Sayfa yükleme süresi
            load_time = self._measure_load_time()
            
            # Sayfa boyutu
            page_size = self._get_page_size()
            
            # Kaynak sayıları
            resources = self._count_resources()
            
            # HTTP istekleri
            http_requests = resources['total']
            
            # Performans skoru hesapla
            score = self._calculate_score(load_time, page_size, http_requests)
            
            # Öneriler oluştur
            suggestions = self._generate_suggestions(load_time, page_size, resources)
            
            return {
                'score': score,
                'load_time': round(load_time, 2),
                'page_size': self._format_size(page_size),
                'page_size_bytes': page_size,
                'http_requests': http_requests,
                'resources': resources,
                'suggestions': suggestions,
                'metrics': {
                    'ttfb': round(load_time * 0.3, 2),  # Time to First Byte tahmini
                    'dom_content_loaded': round(load_time * 0.7, 2),
                    'fully_loaded': round(load_time, 2)
                }
            }
        except Exception as e:
            return {
                'score': 0,
                'error': str(e),
                'suggestions': ['Web sitesine erişim sağlanamadı']
            }
    
    def _measure_load_time(self):
        start = time.time()
        response = requests.get(
            self.url, 
            headers=self.headers, 
            timeout=Config.REQUEST_TIMEOUT,
            allow_redirects=True
        )
        end = time.time()
        response.raise_for_status()
        return end - start
    
    def _get_page_size(self):
        response = requests.get(
            self.url, 
            headers=self.headers, 
            timeout=Config.REQUEST_TIMEOUT
        )
        return len(response.content)
    
    def _count_resources(self):
        response = requests.get(self.url, headers=self.headers, timeout=Config.REQUEST_TIMEOUT)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        resources = {
            'images': len(soup.find_all('img')),
            'scripts': len(soup.find_all('script')),
            'stylesheets': len(soup.find_all('link', rel='stylesheet')),
            'fonts': len(soup.find_all('link', rel='preload', as_='font')),
        }
        resources['total'] = sum(resources.values())
        
        return resources
    
    def _calculate_score(self, load_time, page_size, requests):
        score = 100
        
        # Yükleme süresi skoru
        if load_time > Config.ACCEPTABLE_LOAD_TIME:
            score -= 30
        elif load_time > Config.GOOD_LOAD_TIME:
            score -= 15
        
        # Sayfa boyutu skoru
        if page_size > 3 * 1024 * 1024:  # 3MB
            score -= 20
        elif page_size > 1.5 * 1024 * 1024:  # 1.5MB
            score -= 10
        
        # HTTP istekleri skoru
        if requests > 100:
            score -= 20
        elif requests > 50:
            score -= 10
        
        return max(0, min(100, score))
    
    def _generate_suggestions(self, load_time, page_size, resources):
        suggestions = []
        
        if load_time > Config.ACCEPTABLE_LOAD_TIME:
            suggestions.append('Sayfa yükleme süresi çok yüksek. Sunucu yanıt süresini optimize edin.')
        
        if page_size > 2 * 1024 * 1024:
            suggestions.append('Sayfa boyutu büyük. Görselleri optimize edin ve sıkıştırma kullanın.')
        
        if resources['images'] > 20:
            suggestions.append('Çok fazla görsel var. Lazy loading kullanın.')
        
        if resources['scripts'] > 10:
            suggestions.append('JavaScript dosyalarını birleştirin ve minimize edin.')
        
        if resources['stylesheets'] > 5:
            suggestions.append('CSS dosyalarını birleştirin ve minimize edin.')
        
        if not suggestions:
            suggestions.append('Performans iyi görünüyor!')
        
        return suggestions
    
    def _format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"