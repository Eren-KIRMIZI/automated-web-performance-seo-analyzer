# Automated Web Performance, SEO, Accessibility & Security Analyzer

A comprehensive website analysis tool that evaluates a website’s performance, SEO optimization, accessibility compliance, and security posture.  
The application is built with Python Flask and modern web technologies.

---

## Screenshots

![Performance Analysis](https://github.com/user-attachments/assets/8cb88e9b-acc4-4e0f-9ce8-523cd51cca22)

![SEO & Accessibility Analysis](https://github.com/user-attachments/assets/fe4b9686-7d19-43b0-88ce-cad5531ba024)

![Security Analysis](https://github.com/user-attachments/assets/f92dc1eb-aab2-4e9a-9964-128e6c8c2292)

---

## Features

### Performance Analysis
- Page load time measurement
- Page size calculation
- HTTP request counting
- Resource analysis (images, scripts, CSS)
- Performance scoring and metrics

### SEO Analysis
- Title tag validation
- Meta description check
- Heading structure analysis
- Image alt text verification
- Internal and external link analysis
- Meta tags detection
- Structured data validation

### Accessibility Analysis
- HTML `lang` attribute verification
- ARIA labels validation
- Form label checks
- Semantic HTML usage analysis
- Skip link detection
- Color contrast evaluation

### Security Analysis
- HTTPS usage verification
- SSL certificate validation
- Security headers analysis
- Mixed content detection
- Cookie security attribute checks

---

## Scoring System

Each category is scored on a scale of **0–100**:

| Score Range | Grade | Description  |
|------------|-------|--------------|
| 90–100     | A     | Excellent    |
| 80–89      | B     | Good         |
| 70–79      | C     | Fair         |
| 60–69      | D     | Poor         |
| 0–59       | F     | Very Poor    |

### Overall Score Weighting
- Performance: 30%
- SEO: 30%
- Accessibility: 20%
- Security: 20%

---

## Technologies Used

### Backend
- Flask (Python web framework)
- Requests (HTTP requests)
- BeautifulSoup4 (HTML parsing)
- ssl and socket modules (SSL verification)
- Validators (URL validation)

### Frontend
- HTML5
- CSS3
- Vanilla JavaScript

### Design
- Modern gradient-based UI
- Responsive layout
- Subtle animations for better user experience

---

## Limitations

- No JavaScript rendering  
  Static HTML parsing is used, so dynamically loaded content may not be detected.

- SPA limitations  
  Single Page Applications (React, Vue, Angular) may not be fully analyzed.

- Rate limiting  
  Some websites may block automated requests.

- CDN detection  
  CDN resources may not always be accurately identified.

---

## Disclaimer

This tool provides automated analysis and recommendations.  
Results should be reviewed alongside professional performance, SEO, accessibility, and security audits for production environments.
