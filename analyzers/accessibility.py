import requests
from bs4 import BeautifulSoup
from config import Config

class AccessibilityAnalyzer:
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
            
            # Erişilebilirlik kontrolü
            html_lang = self._check_html_lang()
            aria_labels = self._check_aria_labels()
            form_labels = self._check_form_labels()
            alt_texts = self._check_alt_texts()
            color_contrast = self._check_color_elements()
            semantic_html = self._check_semantic_html()
            skip_links = self._check_skip_links()
            
            # Skor hesapla
            score = self._calculate_score(
                html_lang, aria_labels, form_labels, 
                alt_texts, semantic_html, skip_links
            )
            
            # Öneriler oluştur
            suggestions = self._generate_suggestions(
                html_lang, aria_labels, form_labels, 
                alt_texts, semantic_html, skip_links
            )
            
            return {
                'score': score,
                'html_lang': html_lang,
                'aria_labels': aria_labels,
                'form_labels': form_labels,
                'alt_texts': alt_texts,
                'color_contrast': color_contrast,
                'semantic_html': semantic_html,
                'skip_links': skip_links,
                'suggestions': suggestions
            }
        except Exception as e:
            return {
                'score': 0,
                'error': str(e),
                'suggestions': ['Erişilebilirlik analizi yapılamadı']
            }
    
    def _check_html_lang(self):
        html_tag = self.soup.find('html')
        has_lang = html_tag and html_tag.get('lang')
        
        return {
            'exists': bool(has_lang),
            'value': html_tag.get('lang', '') if html_tag else ''
        }
    
    def _check_aria_labels(self):
        elements_with_aria = self.soup.find_all(attrs={
            'aria-label': True
        })
        
        elements_with_aria_labelledby = self.soup.find_all(attrs={
            'aria-labelledby': True
        })
        
        buttons_without_text = []
        for button in self.soup.find_all('button'):
            if not button.text.strip() and not button.get('aria-label'):
                buttons_without_text.append(True)
        
        return {
            'aria_label_count': len(elements_with_aria),
            'aria_labelledby_count': len(elements_with_aria_labelledby),
            'buttons_without_accessible_name': len(buttons_without_text)
        }
    
    def _check_form_labels(self):
        inputs = self.soup.find_all('input', type=lambda t: t not in ['hidden', 'submit', 'button'])
        textareas = self.soup.find_all('textarea')
        selects = self.soup.find_all('select')
        
        form_elements = inputs + textareas + selects
        
        without_label = 0
        with_label = 0
        
        for element in form_elements:
            element_id = element.get('id')
            has_label = False
            
            # Label ile bağlantı kontrolü
            if element_id:
                label = self.soup.find('label', attrs={'for': element_id})
                if label:
                    has_label = True
            
            # Aria-label kontrolü
            if element.get('aria-label') or element.get('aria-labelledby'):
                has_label = True
            
            # Parent label kontrolü
            if element.find_parent('label'):
                has_label = True
            
            if has_label:
                with_label += 1
            else:
                without_label += 1
        
        total = len(form_elements)
        
        return {
            'total': total,
            'with_label': with_label,
            'without_label': without_label,
            'label_percentage': round(with_label / total * 100, 1) if total > 0 else 100
        }
    
    def _check_alt_texts(self):
        images = self.soup.find_all('img')
        total = len(images)
        
        with_alt = 0
        without_alt = 0
        empty_alt = 0
        
        for img in images:
            alt = img.get('alt')
            if alt is None:
                without_alt += 1
            elif alt.strip() == '':
                empty_alt += 1
            else:
                with_alt += 1
        
        return {
            'total': total,
            'with_alt': with_alt,
            'without_alt': without_alt,
            'empty_alt': empty_alt,
            'alt_percentage': round(with_alt / total * 100, 1) if total > 0 else 100
        }
    
    def _check_color_elements(self):
        # Temel renk öğelerini kontrol et
        styles = self.soup.find_all('style')
        inline_styles = self.soup.find_all(style=True)
        
        return {
            'style_tags': len(styles),
            'inline_styles': len(inline_styles),
            'note': 'Renk kontrastı otomatik olarak hesaplanamıyor, manuel kontrol gerekli'
        }
    
    def _check_semantic_html(self):
        semantic_tags = {
            'header': len(self.soup.find_all('header')),
            'nav': len(self.soup.find_all('nav')),
            'main': len(self.soup.find_all('main')),
            'article': len(self.soup.find_all('article')),
            'section': len(self.soup.find_all('section')),
            'aside': len(self.soup.find_all('aside')),
            'footer': len(self.soup.find_all('footer'))
        }
        
        uses_semantic = sum(1 for count in semantic_tags.values() if count > 0)
        
        return {
            'tags': semantic_tags,
            'semantic_count': uses_semantic,
            'uses_semantic_html': uses_semantic >= 3
        }
    
    def _check_skip_links(self):
        # Skip to main content link kontrolü
        links = self.soup.find_all('a', href=True)
        skip_link = False
        
        for link in links[:5]:  # İlk 5 link kontrol et
            href = link.get('href', '').lower()
            text = link.text.lower()
            if 'skip' in text or 'main' in href or href == '#main-content':
                skip_link = True
                break
        
        return {
            'exists': skip_link
        }
    
    def _calculate_score(self, html_lang, aria_labels, form_labels, 
                        alt_texts, semantic_html, skip_links):
        score = 100
        
        # HTML lang skoru
        if not html_lang['exists']:
            score -= 15
        
        # Form label skoru
        if form_labels['total'] > 0:
            if form_labels['label_percentage'] < 50:
                score -= 20
            elif form_labels['label_percentage'] < 80:
                score -= 10
        
        # Alt text skoru
        if alt_texts['total'] > 0:
            if alt_texts['alt_percentage'] < 50:
                score -= 20
            elif alt_texts['alt_percentage'] < 80:
                score -= 10
        
        # Semantic HTML skoru
        if not semantic_html['uses_semantic_html']:
            score -= 15
        
        # ARIA skoru
        if aria_labels['buttons_without_accessible_name'] > 0:
            score -= 10
        
        # Skip link skoru
        if not skip_links['exists']:
            score -= 10
        
        return max(0, min(100, score))
    
    def _generate_suggestions(self, html_lang, aria_labels, form_labels, 
                             alt_texts, semantic_html, skip_links):
        suggestions = []
        
        if not html_lang['exists']:
            suggestions.append('HTML lang özelliği eksik. Dil belirtin (örn: lang="tr").')
        
        if form_labels['total'] > 0 and form_labels['without_label'] > 0:
            suggestions.append(
                f'{form_labels["without_label"]} form elemanında label eksik.'
            )
        
        if alt_texts['total'] > 0 and alt_texts['without_alt'] > 0:
            suggestions.append(
                f'{alt_texts["without_alt"]} görselde alt text eksik.'
            )
        
        if not semantic_html['uses_semantic_html']:
            suggestions.append(
                'Semantic HTML etiketleri kullanın (header, nav, main, footer vb.).'
            )
        
        if aria_labels['buttons_without_accessible_name'] > 0:
            suggestions.append(
                f'{aria_labels["buttons_without_accessible_name"]} butonun erişilebilir adı yok.'
            )
        
        if not skip_links['exists']:
            suggestions.append(
                '"Skip to main content" linki ekleyin.'
            )
        
        if not suggestions:
            suggestions.append('Erişilebilirlik iyi görünüyor!')
        
        return suggestions