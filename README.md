Automated Web Performance, SEO, Accessibility & Security Analyzer

Comprehensive website analysis tool that evaluates your website's performance, SEO optimization, accessibility standards, and security measures. Built with Python Flask and modern web technologies.

<img width="948" height="545" alt="image" src="https://github.com/user-attachments/assets/8cb88e9b-acc4-4e0f-9ce8-523cd51cca22" />

<img width="979" height="630" alt="image" src="https://github.com/user-attachments/assets/fe4b9686-7d19-43b0-88ce-cad5531ba024" />

<img width="933" height="580" alt="image" src="https://github.com/user-attachments/assets/f92dc1eb-aab2-4e9a-9964-128e6c8c2292" />

Performance Analysis
Page load time measurement
Page size calculation
HTTP requests counting
Resource analysis (images, scripts, CSS)
Performance scoring and metrics

SEO Analysis

Title tag validation
Meta description check
Heading structure analysis
Alt text verification
Internal/external links analysis
Meta tags detection
Structured data validation


Accessibility Analysis

HTML lang attribute check
ARIA labels validation
Form labels verification
Semantic HTML usage
Skip links detection
Color contrast evaluation


Security Analysis

HTTPS verification
SSL certificate validation
Security headers check
Mixed content detection
Cookie security settings


Each category is scored from 0-100:

90-100: Excellent (A)
80-89: Good (B)
70-79: Fair (C)
60-69: Poor (D)
0-59: Very Poor (F)

Overall score is calculated with weighted average:

Performance: 30%
SEO: 30%
Accessibility: 20%
Security: 20%


Technologies Used

Backend: Flask (Python web framework)
HTTP Requests: Requests library
HTML Parsing: BeautifulSoup4
SSL Verification: Python ssl & socket modules
URL Validation: Validators library
Frontend: HTML5, CSS3, Vanilla JavaScript
Design: Modern gradient UI with animations

Limitations

No JavaScript rendering: Uses static HTML parsing, may miss dynamically loaded content
SPA limitations: Single Page Applications (React, Vue, Angular) may not be fully analyzed
Rate limiting: Some websites may block automated requests
CDN detection: May not accurately detect all CDN resources
