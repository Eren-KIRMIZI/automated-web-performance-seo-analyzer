from urllib.parse import urlparse

def calculate_overall_score(performance, seo, accessibility, security):
    """
    Genel skoru hesaplar
    Ağırlıklar: Performance %30, SEO %30, Accessibility %20, Security %20
    """
    weights = {
        'performance': 0.30,
        'seo': 0.30,
        'accessibility': 0.20,
        'security': 0.20
    }
    
    overall = (
        performance * weights['performance'] +
        seo * weights['seo'] +
        accessibility * weights['accessibility'] +
        security * weights['security']
    )
    
    return round(overall, 1)

def format_url(url):
    """
    URL'yi formatlar ve normalleştirir
    """
    url = url.strip()
    
    # Protokol yoksa ekle
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Trailing slash kaldır
    if url.endswith('/') and len(url) > 8:
        url = url[:-1]
    
    return url

def get_score_grade(score):
    """
    Skora göre harf notu verir
    """
    if score >= 90:
        return 'A'
    elif score >= 80:
        return 'B'
    elif score >= 70:
        return 'C'
    elif score >= 60:
        return 'D'
    else:
        return 'F'

def get_score_color(score):
    """
    Skora göre renk kodu verir
    """
    if score >= 80:
        return '#22c55e'  # Yeşil
    elif score >= 60:
        return '#eab308'  # Sarı
    else:
        return '#ef4444'  # Kırmızı

def truncate_text(text, max_length=100):
    """
    Metni kısaltır
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + '...'

def get_domain_from_url(url):
    """
    URL'den domain çıkarır
    """
    parsed = urlparse(url)
    return parsed.netloc