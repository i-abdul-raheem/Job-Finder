# German Student Job Finder

A comprehensive web application that helps students find working positions in Germany by aggregating jobs from multiple sources and generating personalized cover letters.

## Features

- **Multi-Source Job Search**: Searches LinkedIn, Indeed, Xing, StepStone, and Glassdoor
- **Smart Filtering**: Filter by area, remote/onsite preference, and field
- **AI-Powered Cover Letters**: Generate personalized cover letters using OpenAI
- **Modern Web Interface**: Clean, responsive design with Bootstrap
- **Export Functionality**: Export job results to JSON
- **Real-time Search**: Live job search with loading indicators

## Supported Job Sources

- **LinkedIn**: Professional networking platform
- **Indeed**: Global job search engine
- **Xing**: German professional network
- **StepStone**: European job portal
- **Glassdoor**: Company reviews and job listings

## Supported Fields

- Data Science
- Machine Learning
- Natural Language Processing (NLP)
- Software Engineering
- Web Development
- Mobile Development
- DevOps
- Cybersecurity
- Business Intelligence
- Marketing
- Finance
- Human Resources
- Sales
- Research

## Installation

### Prerequisites

- Python 3.8+
- Chrome browser (for Selenium web scraping)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd german-student-job-finder
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure settings** (optional)
   - Edit `config.py` to customize search settings

5. **Install Chrome WebDriver**
   ```bash
   # The webdriver-manager will handle this automatically
   # But you can also install Chrome browser if not already installed
   ```

## Usage

### Running the Application

1. **Start the web server**
   ```bash
   python app.py
   ```

2. **Open your browser**
   Navigate to `http://localhost:5000`

3. **Search for jobs**
   - Enter your preferred area/city
   - Select work type (remote/onsite/any)
   - Choose your field of interest
   - Click "Search Jobs"

4. **Export jobs** (optional)
   - Click "Export Jobs" to download results as JSON

### Features in Detail

#### Job Search
- **Area**: Enter German cities (Berlin, Munich, Hamburg, etc.)
- **Work Type**: Filter by remote, on-site, or any
- **Field**: Select from predefined list of fields
- **Results**: Sorted by relevance with source indicators



#### Export Functionality
- **JSON Format**: Structured data export
- **Timestamped**: Files include search date/time
- **Complete Data**: Includes all job details and links

## Technical Details

### Architecture

```
├── app.py                 # Main Flask application
├── job_scraper.py         # Job scraping from multiple sources
├── job_filter.py          # Job filtering and sorting logic
├── config.py              # Configuration and constants
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
│   └── index.html         # Main web interface
├── static/                # Static assets
│   ├── css/
│   │   └── style.css      # Custom styles
│   └── js/
│       └── app.js         # Frontend JavaScript
└── README.md              # This file
```

### Dependencies

- **Flask**: Web framework
- **Selenium**: Web scraping for dynamic sites
- **BeautifulSoup**: HTML parsing
- **Requests**: HTTP requests
- **Bootstrap**: Frontend styling
- **Font Awesome**: Icons



## Ethical Considerations

### Web Scraping
- Respects robots.txt files
- Implements delays between requests
- Uses proper user agents
- Limited to public job listings

### Rate Limiting
- Built-in delays between requests
- Limits results per source
- Graceful error handling

### Data Privacy
- No personal data stored
- Job data is temporary
- No tracking or analytics

## Troubleshooting

### Common Issues

1. **Chrome WebDriver Issues**
   ```bash
   # Update Chrome browser
   # The webdriver-manager should handle driver updates automatically
   ```

2. **Scraping Errors**
   - Check internet connection
   - Some sites may block automated access
   - Try again later

3. **No Jobs Found**
   - Try different search terms
   - Check if job sites are accessible
   - Verify area/city spelling

4. **Scraping Blocked**
   - Some sites may block automated access
   - Try again later
   - Consider using VPN if needed

### Performance Tips

- Use specific cities rather than regions
- Limit search to popular fields
- Run during off-peak hours
- Consider using VPN for better access

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Please respect the terms of service of job sites and use responsibly.

## Disclaimer

This tool is for educational and personal use only. Users are responsible for:
- Complying with job sites' terms of service
- Using scraped data responsibly
- Respecting rate limits and robots.txt
- Verifying job information before applying

The developers are not responsible for any misuse of this tool. 