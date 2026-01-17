import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from config import Config

class SEOAnalyzer:
    def __init__(self, url):
        self.url = url
        self.headers = {'User-Agent': Config.USER_AGENT}
        self.soup = None
        
    def analyze(self):
        try:
            response = requests.get(
                self.url, 
                headers=self.headers, 
                timeout=Config.REQUEST_TIMEOUT
            )
            response.raise_for_status()
            self.soup = BeautifulSoup(response.content, 'html.parser')
            
            # SEO elementlerini analiz et
            title = self._analyze_title()
            description = self._analyze_description()
            headings = self._analyze_headings()
            images = self._analyze_images()
            links = self._analyze_links()
            meta_tags = self._analyze_meta_tags()
            structured_data = self._check_structured_data()
            
            # Skor hesapla
            score = self._calculate_score(title, description, headings, images, meta_tags)
            
            # Öneriler oluştur
            suggestions = self._generate_suggestions(
                title, description, headings, images, meta_tags
            )
            
            return {
                'score': score,
                'title': title,
                'description': description,
                'headings': headings,
                'images': images,
                'links': links,
                'meta_tags': meta_tags,
                'structured_data': structured_data,
                'suggestions': suggestions
            }
        except Exception as e:
            return {
                'score': 0,
                'error': str(e),
                'suggestions': ['SEO analizi yapılamadı']
            }
    
    def _analyze_title(self):
        title_tag = self.soup.find('title')
        if not title_tag:
            return {
                'exists': False,
                'content': '',
                'length': 0,
                'status': 'missing'
            }
        
        content = title_tag.text.strip()
        length = len(content)
        
        if length < Config.MIN_TITLE_LENGTH:
            status = 'too_short'
        elif length > Config.MAX_TITLE_LENGTH:
            status = 'too_long'
        else:
            status = 'good'
        
        return {
            'exists': True,
            'content': content,
            'length': length,
            'status': status
        }
    
    def _analyze_description(self):
        desc_tag = self.soup.find('meta', attrs={'name': 'description'})
        if not desc_tag or not desc_tag.get('content'):
            return {
                'exists': False,
                'content': '',
                'length': 0,
                'status': 'missing'
            }
        
        content = desc_tag.get('content', '').strip()
        length = len(content)
        
        if length < Config.MIN_DESCRIPTION_LENGTH:
            status = 'too_short'
        elif length > Config.MAX_DESCRIPTION_LENGTH:
            status = 'too_long'
        else:
            status = 'good'
        
        return {
            'exists': True,
            'content': content,
            'length': length,
            'status': status
        }
    
    def _analyze_headings(self):
        headings = {}
        for i in range(1, 7):
            tags = self.soup.find_all(f'h{i}')
            headings[f'h{i}'] = {
                'count': len(tags),
                'texts': [tag.text.strip()[:50] for tag in tags[:3]]  # İlk 3 başlık
            }
        
        return headings
    
    def _analyze_images(self):
        images = self.soup.find_all('img')
        total = len(images)
        without_alt = len([img for img in images if not img.get('alt')])
        
        return {
            'total': total,
            'without_alt': without_alt,
            'with_alt': total - without_alt,
            'alt_percentage': round((total - without_alt) / total * 100, 1) if total > 0 else 0
        }
    
    def _analyze_links(self):
        links = self.soup.find_all('a', href=True)
        domain = urlparse(self.url).netloc
        
        internal = 0
        external = 0
        broken = 0
        
        for link in links:
            href = link.get('href', '')
            if href.startswith('#') or href.startswith('javascript:'):
                continue
            
            link_domain = urlparse(href).netloc
            if not link_domain or link_domain == domain:
                internal += 1
            else:
                external += 1
        
        return {
            'total': len(links),
            'internal': internal,
            'external': external,
            'broken': broken
        }
    
    def _analyze_meta_tags(self):
        meta_tags = {
            'robots': self.soup.find('meta', attrs={'name': 'robots'}),
            'viewport': self.soup.find('meta', attrs={'name': 'viewport'}),
            'canonical': self.soup.find('link', attrs={'rel': 'canonical'}),
            'og_title': self.soup.find('meta', attrs={'property': 'og:title'}),
            'og_description': self.soup.find('meta', attrs={'property': 'og:description'}),
            'og_image': self.soup.find('meta', attrs={'property': 'og:image'}),
            'twitter_card': self.soup.find('meta', attrs={'name': 'twitter:card'})
        }
        
        return {
            key: bool(value) for key, value in meta_tags.items()
        }
    
    def _check_structured_data(self):
        # JSON-LD structured data kontrolü
        json_ld = self.soup.find_all('script', type='application/ld+json')
        microdata = self.soup.find_all(attrs={'itemtype': True})
        
        return {
            'json_ld': len(json_ld) > 0,
            'microdata': len(microdata) > 0,
            'count': len(json_ld) + len(microdata)
        }
    
    def _calculate_score(self, title, description, headings, images, meta_tags):
        score = 100
        
        # Title skoru
        if not title['exists']:
            score -= 20
        elif title['status'] != 'good':
            score -= 10
        
        # Description skoru
        if not description['exists']:
            score -= 20
        elif description['status'] != 'good':
            score -= 10
        
        # Heading skoru
        if headings['h1']['count'] == 0:
            score -= 15
        elif headings['h1']['count'] > 1:
            score -= 5
        
        # Alt text skoru
        if images['total'] > 0 and images['alt_percentage'] < 50:
            score -= 15
        elif images['total'] > 0 and images['alt_percentage'] < 80:
            score -= 5
        
        # Meta tags skoru
        if not meta_tags['viewport']:
            score -= 10
        if not meta_tags['og_title']:
            score -= 5
        
        return max(0, min(100, score))
    
    def _generate_suggestions(self, title, description, headings, images, meta_tags):
        suggestions = []
        
        if not title['exists']:
            suggestions.append('Title etiketi eksik. Sayfa başlığı ekleyin.')
        elif title['status'] == 'too_short':
            suggestions.append(f'Title çok kısa ({title["length"]} karakter). En az {Config.MIN_TITLE_LENGTH} karakter olmalı.')
        elif title['status'] == 'too_long':
            suggestions.append(f'Title çok uzun ({title["length"]} karakter). En fazla {Config.MAX_TITLE_LENGTH} karakter olmalı.')
        
        if not description['exists']:
            suggestions.append('Meta description eksik. Açıklama ekleyin.')
        elif description['status'] == 'too_short':
            suggestions.append(f'Meta description çok kısa. En az {Config.MIN_DESCRIPTION_LENGTH} karakter olmalı.')
        
        if headings['h1']['count'] == 0:
            suggestions.append('H1 başlığı eksik. Ana başlık ekleyin.')
        elif headings['h1']['count'] > 1:
            suggestions.append('Birden fazla H1 başlığı var. Tek H1 kullanın.')
        
        if images['total'] > 0 and images['alt_percentage'] < 80:
            suggestions.append(f'{images["without_alt"]} görselde alt text eksik.')
        
        if not meta_tags['viewport']:
            suggestions.append('Viewport meta etiketi eksik. Mobil uyumluluk için ekleyin.')
        
        if not meta_tags['og_title']:
            suggestions.append('Open Graph meta etiketleri eksik. Sosyal medya paylaşımı için ekleyin.')
        
        if not suggestions:
            suggestions.append('SEO optimizasyonu iyi görünüyor!')
        
        return suggestions