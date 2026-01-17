import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Analyzer ayarları
    REQUEST_TIMEOUT = 30
    MAX_PAGE_SIZE = 10 * 1024 * 1024  # 10MB
    USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    
    # SEO ayarları
    MIN_TITLE_LENGTH = 30
    MAX_TITLE_LENGTH = 60
    MIN_DESCRIPTION_LENGTH = 120
    MAX_DESCRIPTION_LENGTH = 160
    
    # Performance ayarları
    GOOD_LOAD_TIME = 2.0  # saniye
    ACCEPTABLE_LOAD_TIME = 4.0  # saniye
    
    # SSL ayarları
    SSL_CHECK_ENABLED = True
    
    # Cache ayarları
    ENABLE_CACHE = False