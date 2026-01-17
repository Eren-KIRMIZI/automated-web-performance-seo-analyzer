import requests
import ssl
import socket
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from config import Config

class SecurityAnalyzer:
    def __init__(self, url):
        self.url = url
        self.headers = {'User-Agent': Config.USER_AGENT}
        self.parsed_url = urlparse(url)
        
    def analyze(self):
        try:
            # Güvenlik kontrolü
            https = self._check_https()
            ssl_cert = self._check_ssl_certificate()
            security_headers = self._check_security_headers()
            mixed_content = self._check_mixed_content()
            cookies = self._check_cookies()
            
            # Skor hesapla
            score = self._calculate_score(
                https, ssl_cert, security_headers, mixed_content
            )
            
            # Öneriler oluştur
            suggestions = self._generate_suggestions(
                https, ssl_cert, security_headers, mixed_content
            )
            
            return {
                'score': score,
                'https': https,
                'ssl_certificate': ssl_cert,
                'security_headers': security_headers,
                'mixed_content': mixed_content,
                'cookies': cookies,
                'suggestions': suggestions
            }
        except Exception as e:
            return {
                'score': 0,
                'error': str(e),
                'suggestions': ['Güvenlik analizi yapılamadı']
            }
    
    def _check_https(self):
        return {
            'enabled': self.parsed_url.scheme == 'https',
            'protocol': self.parsed_url.scheme
        }
    
    def _check_ssl_certificate(self):
        if self.parsed_url.scheme != 'https':
            return {
                'valid': False,
                'reason': 'HTTPS kullanılmıyor'
            }
        
        try:
            hostname = self.parsed_url.netloc
            port = 443
            
            context = ssl.create_default_context()
            with socket.create_connection((hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    return {
                        'valid': True,
                        'issuer': dict(x[0] for x in cert['issuer']),
                        'version': cert['version'],
                        'subject': dict(x[0] for x in cert['subject'])
                    }
        except Exception as e:
            return {
                'valid': False,
                'reason': str(e)
            }
    
    def _check_security_headers(self):
        try:
            response = requests.get(
                self.url, 
                headers=self.headers, 
                timeout=Config.REQUEST_TIMEOUT
            )
            
            headers = response.headers
            
            security_headers = {
                'strict_transport_security': 'Strict-Transport-Security' in headers,
                'content_security_policy': 'Content-Security-Policy' in headers,
                'x_content_type_options': 'X-Content-Type-Options' in headers,
                'x_frame_options': 'X-Frame-Options' in headers,
                'x_xss_protection': 'X-XSS-Protection' in headers,
                'referrer_policy': 'Referrer-Policy' in headers,
                'permissions_policy': 'Permissions-Policy' in headers
            }
            
            header_values = {}
            for key in ['Strict-Transport-Security', 'Content-Security-Policy', 
                       'X-Frame-Options', 'Referrer-Policy']:
                if key in headers:
                    header_values[key] = headers[key]
            
            return {
                'headers': security_headers,
                'values': header_values,
                'total': sum(security_headers.values()),
                'missing': [k for k, v in security_headers.items() if not v]
            }
        except Exception as e:
            return {
                'headers': {},
                'error': str(e)
            }
    
    def _check_mixed_content(self):
        if self.parsed_url.scheme != 'https':
            return {
                'found': False,
                'reason': 'Site HTTPS kullanmıyor'
            }
        
        try:
            response = requests.get(
                self.url, 
                headers=self.headers, 
                timeout=Config.REQUEST_TIMEOUT
            )
            soup = BeautifulSoup(response.content, 'html.parser')
            
            mixed_content_elements = []
            
            # Script kontrolü
            for script in soup.find_all('script', src=True):
                if script['src'].startswith('http://'):
                    mixed_content_elements.append({
                        'type': 'script',
                        'src': script['src']
                    })
            
            # CSS kontrolü
            for link in soup.find_all('link', href=True):
                if link['href'].startswith('http://'):
                    mixed_content_elements.append({
                        'type': 'stylesheet',
                        'src': link['href']
                    })
            
            # Görsel kontrolü
            for img in soup.find_all('img', src=True):
                if img['src'].startswith('http://'):
                    mixed_content_elements.append({
                        'type': 'image',
                        'src': img['src']
                    })
            
            return {
                'found': len(mixed_content_elements) > 0,
                'count': len(mixed_content_elements),
                'elements': mixed_content_elements[:5]  # İlk 5 örnek
            }
        except Exception as e:
            return {
                'found': False,
                'error': str(e)
            }
    
    def _check_cookies(self):
        try:
            response = requests.get(
                self.url, 
                headers=self.headers, 
                timeout=Config.REQUEST_TIMEOUT
            )
            
            cookies = response.cookies
            
            cookie_analysis = {
                'total': len(cookies),
                'secure': 0,
                'httponly': 0,
                'samesite': 0
            }
            
            for cookie in cookies:
                if cookie.secure:
                    cookie_analysis['secure'] += 1
                if cookie.has_nonstandard_attr('HttpOnly'):
                    cookie_analysis['httponly'] += 1
                if cookie.has_nonstandard_attr('SameSite'):
                    cookie_analysis['samesite'] += 1
            
            return cookie_analysis
        except Exception as e:
            return {
                'total': 0,
                'error': str(e)
            }
    
    def _calculate_score(self, https, ssl_cert, security_headers, mixed_content):
        score = 100
        
        # HTTPS skoru
        if not https['enabled']:
            score -= 40
        
        # SSL sertifika skoru
        if https['enabled'] and not ssl_cert['valid']:
            score -= 20
        
        # Security headers skoru
        header_count = security_headers.get('total', 0)
        if header_count == 0:
            score -= 25
        elif header_count < 3:
            score -= 15
        elif header_count < 5:
            score -= 5
        
        # Mixed content skoru
        if mixed_content.get('found', False):
            score -= 15
        
        return max(0, min(100, score))
    
    def _generate_suggestions(self, https, ssl_cert, security_headers, mixed_content):
        suggestions = []
        
        if not https['enabled']:
            suggestions.append('HTTPS kullanın. HTTP güvenli değildir.')
        
        if https['enabled'] and not ssl_cert['valid']:
            suggestions.append('SSL sertifikası geçersiz veya süresi dolmuş.')
        
        missing_headers = security_headers.get('missing', [])
        if 'strict_transport_security' in missing_headers:
            suggestions.append('HSTS (Strict-Transport-Security) header ekleyin.')
        
        if 'content_security_policy' in missing_headers:
            suggestions.append('Content-Security-Policy header ekleyin.')
        
        if 'x_frame_options' in missing_headers:
            suggestions.append('X-Frame-Options header ekleyin (clickjacking koruması).')
        
        if 'x_content_type_options' in missing_headers:
            suggestions.append('X-Content-Type-Options header ekleyin.')
        
        if mixed_content.get('found', False):
            suggestions.append(
                f'{mixed_content["count"]} adet mixed content bulundu. '
                'Tüm kaynakları HTTPS üzerinden yükleyin.'
            )
        
        if not suggestions:
            suggestions.append('Güvenlik iyi görünüyor!')
        
        return suggestions