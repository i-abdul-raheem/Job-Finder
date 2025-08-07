#!/usr/bin/env python3
"""
Job Scraper Module

Handles scraping jobs from various German job sites including LinkedIn, Indeed, Xing, and others.
"""

import time
import random
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from fake_useragent import UserAgent
from typing import List, Dict, Optional
from datetime import datetime


class JobScraper:
    """Scrapes jobs from multiple sources."""
    
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        # Use system-installed Chromium instead of downloading Chrome
        self.chromedriver_path = "/usr/bin/chromedriver"
        
    def search_all_sources(self, area: str, remote_preference: str, field: str, state: str = "", fetch_descriptions: bool = False) -> List[Dict]:
        """Search all available job sources."""
        all_jobs = []
        
        # Search different sources
        sources = [
            self._search_linkedin,
            # self._search_indeed,  # Skipped as requested
            self._search_xing,
            self._search_stepstone
        ]
        
        for source_func in sources:
            try:
                jobs = source_func(area, remote_preference, field, state, fetch_descriptions)
                all_jobs.extend(jobs)
                time.sleep(random.uniform(2, 4))  # Be respectful with longer delays
            except Exception as e:
                continue
        
        return all_jobs
    
    def _search_linkedin(self, area: str, remote_preference: str, field: str, state: str = "", fetch_descriptions: bool = False) -> List[Dict]:
        """Search LinkedIn for student jobs."""
        jobs = []
        
        try:
            # LinkedIn search URL - use the correct format
            search_terms = f"{field}"
            if remote_preference == "remote":
                search_terms += " remote"
            
            location_param = state if state else area
            if not location_param or location_param.lower() == "other/any":
                location_param = "Germany"
            url = f"https://www.linkedin.com/jobs/search/?keywords={search_terms}&location={location_param}"
            
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={self.ua.random}")
            chrome_options.binary_location = "/usr/bin/chromium"
            
            driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)
            
            try:
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                driver.get(url)
                time.sleep(random.uniform(3, 5))
                
                job_cards = []
                selectors_to_try = [
                    "li.ember-view.jobs-search__job-details",
                    "div.job-search-card",
                    "li.jobs-search__job-details",
                    "div[data-job-id]",
                    "li[data-job-id]",
                    "li[id^='ember']",
                    "div[id^='ember']",
                    "article[id^='ember']",
                    "li.ember-view",
                    "div.ember-view"
                ]
                for selector in selectors_to_try:
                    try:
                        WebDriverWait(driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        job_cards = driver.find_elements(By.CSS_SELECTOR, selector)
                        if job_cards:
                            break
                    except:
                        continue
                if not job_cards:
                    return jobs
                for card in job_cards:
                    try:
                        title_elem = None
                        company_elem = None
                        location_elem = None
                        link_elem = None
                        # Try multiple selectors for each element
                        title_selectors = [
                            ".job-details-jobs-unified-top-card__job-title h1",
                            "div.job-details-jobs-unified-top-card__job-title h1",
                            ".job-details-jobs-unified-top-card__job-title h1.t-24.t-bold.inline",
                            "h1.t-24.t-bold.inline",
                            ".job-details-jobs-unified-top-card__job-title",
                            "h3.base-search-card__title",
                            ".job-search-card__title",
                            "h3[data-testid='job-search-card__title']",
                            "h3",
                            "a[data-testid='job-search-card__title']",
                            "h2.base-search-card__title",
                            "h2.job-search-card__title",
                            "h2",
                            "a.job-search-card__title",
                            "a.base-search-card__title",
                            "h3.base-search-card__title",
                            "h2.base-search-card__title",
                            "a.base-search-card__title",
                            "h3",
                            "h2",
                            "a",
                            "span[aria-hidden='true']",
                            "span.job-search-card__title",
                            "span.base-search-card__title",
                            "div[data-testid='job-search-card__title']",
                            "div.job-search-card__title",
                            "div.base-search-card__title",
                            "span[class*='title']",
                            "div[class*='title']",
                            "h3 span",
                            "h2 span",
                            "a span"
                        ]
                        for selector in title_selectors:
                            try:
                                title_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        company_selectors = [
                            ".job-details-jobs-unified-top-card__company-name a",
                            "div.job-details-jobs-unified-top-card__company-name a",
                            ".job-details-jobs-unified-top-card__company-name a.boccYPESVgntLshtoGqPfbMWzuiJEcFHQcXo",
                            "a.boccYPESVgntLshtoGqPfbMWzuiJEcFHQcXo",
                            ".job-details-jobs-unified-top-card__company-name",
                            "h4.base-search-card__subtitle",
                            ".job-search-card__subtitle",
                            ".job-search-card__company",
                            "span[data-testid='job-search-card__company']",
                            "span.base-search-card__subtitle",
                            "span.job-search-card__subtitle",
                            "div.base-search-card__subtitle",
                            "div.job-search-card__subtitle",
                            "a.base-search-card__subtitle",
                            "a.job-search-card__subtitle",
                            "h4.base-search-card__subtitle",
                            "span.base-search-card__subtitle",
                            "div.base-search-card__subtitle",
                            "h4",
                            "span"
                        ]
                        for selector in company_selectors:
                            try:
                                company_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        location_selectors = [
                            ".job-details-jobs-unified-top-card__tertiary-description-container span.tvm__text.tvm__text--low-emphasis",
                            ".tvm__text.tvm__text--low-emphasis",
                            "span.tvm__text.tvm__text--low-emphasis",
                            ".job-details-jobs-unified-top-card__tertiary-description-container span",
                            ".job-search-card__location",
                            ".job-search-card__metadata",
                            "span[data-testid='job-search-card__location']",
                            ".base-search-card__metadata",
                            "span.base-search-card__metadata",
                            "div.base-search-card__metadata",
                            "span.job-search-card__metadata",
                            "div.job-search-card__metadata",
                            ".job-search-card__location span",
                            ".base-search-card__location"
                        ]
                        for selector in location_selectors:
                            try:
                                location_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        link_selectors = [
                            "a[data-testid='job-search-card__title']",
                            "a.job-search-card__title",
                            "a.base-search-card__title",
                            "a[href*='/jobs/view/']",
                            "a"
                        ]
                        for selector in link_selectors:
                            try:
                                link_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        # Only create job if we have at least title and company
                        if title_elem and company_elem:
                            title_text = title_elem.get_attribute('textContent').strip() if title_elem else 'Unknown Title'
                            if not title_text and title_elem:
                                try:
                                    title_text = title_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    title_text = 'Unknown Title'
                            company_text = company_elem.get_attribute('textContent').strip() if company_elem else 'Unknown Company'
                            if not company_text and company_elem:
                                try:
                                    company_text = company_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    company_text = 'Unknown Company'
                            location_text = location_elem.get_attribute('textContent').strip() if location_elem else 'Unknown Location'
                            if not location_text and location_elem:
                                try:
                                    location_text = location_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    location_text = 'Unknown Location'
                            job_link = '#'
                            if link_elem:
                                href = link_elem.get_attribute('href')
                                if href:
                                    if href.startswith('/jobs/view/'):
                                        job_link = 'https://www.linkedin.com' + href
                                    elif href.startswith('http'):
                                        job_link = href
                                    else:
                                        job_link = href
                            # Fetch job description from job_link
                            job_description = ''
                            if fetch_descriptions and job_link and job_link.startswith('http'):
                                try:
                                    desc_driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)
                                    desc_driver.get(job_link)
                                    time.sleep(random.uniform(2, 4))
                                    # Try multiple selectors for job description
                                    desc_selectors = [
                                        'div.jobs-description-content__text--stretch',
                                        'div.jobs-description-content__text',
                                        'div.description__text',
                                        'div.show-more-less-html__markup',
                                        'div.jobs-description__container',
                                        'section.description',
                                        'div.description',
                                        'div[class*="description"]',
                                        'section[class*="description"]',
                                        'div[data-test-description]'
                                    ]
                                    try:
                                        for desc_selector in desc_selectors:
                                            try:
                                                desc_elem = desc_driver.find_element(By.CSS_SELECTOR, desc_selector)
                                                job_description = desc_elem.text.strip()
                                                if job_description:
                                                    # Clean HTML tags from the description
                                                    soup = BeautifulSoup(job_description, 'html.parser')
                                                    job_description = soup.get_text(separator=' ', strip=True)
                                                    break
                                            except:
                                                continue
                                    finally:
                                        desc_driver.quit()
                                except Exception as e:
                                    job_description = ''
                            else:
                                job_description = ''
                            job = {
                                'title': title_text,
                                'company': company_text,
                                'location': location_text,
                                'link': job_link,
                                'source': 'LinkedIn',
                                'field': field,
                                'remote': self._detect_remote((title_text) + " " + card.text),
                                'description': job_description
                            }
                            jobs.append(job)
                        else:
                            # Enhanced fallback: try to extract any meaningful text from the card
                            card_text = card.text.strip()
                            # NEW: Try to find t-14 artdeco-card child and parse its text
                            try:
                                details_elem = card.find_element(By.CSS_SELECTOR, ".t-14.artdeco-card")
                                details_text = details_elem.text.strip()
                                lines = [line.strip() for line in details_text.split('\n') if line.strip()]
                                title = lines[0] if len(lines) > 0 else 'Unknown Title'
                                company = lines[1] if len(lines) > 1 else 'Unknown Company'
                                location = lines[2] if len(lines) > 2 else 'Unknown Location'
                                # Get the link
                                job_link = '#'
                                if link_elem:
                                    href = link_elem.get_attribute('href')
                                    if href:
                                        if href.startswith('/jobs/view/'):
                                            job_link = 'https://www.linkedin.com' + href
                                        elif href.startswith('http'):
                                            job_link = href
                                        else:
                                            job_link = href
                                job = {
                                    'title': title,
                                    'company': company,
                                    'location': location,
                                    'link': job_link,
                                    'source': 'LinkedIn',
                                    'field': field,
                                    'remote': self._detect_remote(details_text)
                                }
                                jobs.append(job)
                            except Exception as e:
                                if card_text and len(card_text) > 10:
                                    lines = [line.strip() for line in card_text.split('\n') if line.strip()]
                                    
                                    if len(lines) >= 2:
                                        # Try to intelligently parse the lines
                                        title = lines[0][:100] if lines[0] else 'Unknown Title'
                                        company = 'Unknown Company'
                                        location = 'Unknown Location'
                                        
                                        # Look for company in subsequent lines
                                        for i, line in enumerate(lines[1:], 1):
                                            if len(line) > 3 and len(line) < 50 and not any(char in line for char in ['•', '|', '-', 'Remote', 'Full-time', 'Part-time']):
                                                company = line[:100]
                                                # Look for location in next line
                                                if i + 1 < len(lines):
                                                    location = lines[i + 1][:100]
                                                break
                                        
                                        # Get the link
                                        job_link = '#'
                                        if link_elem:
                                            href = link_elem.get_attribute('href')
                                            if href:
                                                if href.startswith('/jobs/view/'):
                                                    job_link = 'https://www.linkedin.com' + href
                                                elif href.startswith('http'):
                                                    job_link = href
                                                else:
                                                    job_link = href
                                        
                                        job = {
                                            'title': title,
                                            'company': company,
                                            'location': location,
                                            'link': job_link,
                                            'source': 'LinkedIn',
                                            'field': field,
                                            'remote': self._detect_remote(card_text)
                                        }
                                        jobs.append(job)
                                    else:
                                        pass
                                else:
                                    pass
                                    if not title_elem:
                                        pass
                                    if not company_elem:
                                        pass
                        
                    except Exception as e:
                        continue
                        
            finally:
                driver.quit()
                
        except Exception as e:
            pass
        
        return jobs
    
    def _search_indeed(self, area: str, remote_preference: str, field: str, state: str = "", fetch_descriptions: bool = False) -> List[Dict]:
        """Search Indeed for student jobs using Selenium."""
        jobs = []
        
        try:
            search_terms = f"{field}"
            location_param = state if state else area
            if not location_param or location_param.lower() == "other/any":
                location_param = "Deutschland"
            
            url = f"https://de.indeed.com/jobs?q={search_terms}&l={location_param}&lang=en"
            
            # Use Selenium for Indeed (they have strong anti-bot measures)
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={self.ua.random}")
            chrome_options.binary_location = "/usr/bin/chromium"
            
            driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)
            
            try:
                # Execute script to remove webdriver property
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                
                driver.get(url)
                time.sleep(random.uniform(3, 5))  # Random delay
                
                # Wait for job listings to load - try multiple selectors
                job_cards = []
                selectors_to_try = [
                    "div.job_seen_beacon",
                    "div[data-jk]",
                    "div[data-testid='job-card']",
                    "div.cardOutline",
                    "div.mosaic-provider-jobcards-wrc279",
                    "li.css-1ac2h1w div.job_seen_beacon",
                    "div.job_seen_beacon"
                ]
                
                for selector in selectors_to_try:
                    try:
                        WebDriverWait(driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        job_cards = driver.find_elements(By.CSS_SELECTOR, selector)
                        if job_cards:
                            break
                    except:
                        continue
                
                if not job_cards:
                    return jobs
                
                for card in job_cards[:10]:  # Limit to first 10
                    try:
                        # Try multiple selectors for each element
                        title_elem = None
                        company_elem = None
                        location_elem = None
                        link_elem = None
                        
                        # Try different title selectors based on the actual HTML structure
                        title_selectors = [
                            "h2.jobTitle a.jcs-JobTitle",
                            "h2.jobTitle",
                            "a.jcs-JobTitle",
                            "h2[data-testid='jobTitle']",
                            "a[data-testid='jobTitle']",
                            "span[id^='jobTitle-']",
                            "h2",
                            "a"
                        ]
                        for selector in title_selectors:
                            try:
                                title_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Try different company selectors based on the actual HTML structure
                        company_selectors = [
                            "span[data-testid='company-name']",
                            "span.css-1h7lukg",
                            "span.companyName",
                            ".companyName",
                            "span[data-testid='companyName']",
                            ".company"
                        ]
                        for selector in company_selectors:
                            try:
                                company_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Try different location selectors based on the actual HTML structure
                        location_selectors = [
                            "div[data-testid='text-location']",
                            "div.css-1restlb",
                            "div.companyLocation",
                            ".companyLocation",
                            "span[data-testid='companyLocation']",
                            ".location"
                        ]
                        for selector in location_selectors:
                            try:
                                location_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Try different link selectors
                        link_selectors = [
                            "a.jcs-JobTitle",
                            "a[data-testid='jobTitle']",
                            "a",
                            "h2 a"
                        ]
                        for selector in link_selectors:
                            try:
                                link_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Only create job if we have at least title and company
                        if title_elem and company_elem:
                            # Get text from elements, including child elements
                            title_text = title_elem.get_attribute('textContent').strip() if title_elem else 'Unknown Title'
                            if not title_text and title_elem:
                                try:
                                    title_text = title_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    title_text = 'Unknown Title'
                            
                            company_text = company_elem.get_attribute('textContent').strip() if company_elem else 'Unknown Company'
                            if not company_text and company_elem:
                                try:
                                    company_text = company_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    company_text = 'Unknown Company'
                            
                            location_text = location_elem.get_attribute('textContent').strip() if location_elem else 'Unknown Location'
                            if not location_text and location_elem:
                                try:
                                    location_text = location_elem.find_element(By.CSS_SELECTOR, "*").text.strip()
                                except:
                                    location_text = 'Unknown Location'
                            
                            href = link_elem.get_attribute('href') if link_elem else None
                            job = {
                                'title': title_text,
                                'company': company_text,
                                'location': location_text,
                                'link': 'https://de.indeed.com' + href if href else '#',
                                'source': 'Indeed',
                                'field': field,
                                'remote': self._detect_remote((title_text) + " " + card.text)
                            }
                            jobs.append(job)
                        
                    except Exception as e:
                        continue
                        
            finally:
                driver.quit()
                
        except Exception as e:
            pass
        
        return jobs
    
    def _search_xing(self, area: str, remote_preference: str, field: str, state: str = "", fetch_descriptions: bool = False) -> List[Dict]:
        """Search Xing for student jobs."""
        jobs = []
        
        try:
            search_terms = f"{field}"
            location_param = state if state else area
            if not location_param or location_param.lower() == "other/any":
                location_param = "Deutschland"
            
            url = f"https://www.xing.com/jobs/search?keywords={search_terms}&location={location_param}"
            
            response = self.session.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings - updated selectors based on actual HTML structure
            job_cards = soup.find_all('article', class_='liaZzL')
            if not job_cards:
                job_cards = soup.find_all('article', class_='job-teaser-list-item-styles__Card-sc-8450a8b5-0')
            if not job_cards:
                job_cards = soup.find_all('article', class_='result__Item-sc-c5f36380-0')
            if not job_cards:
                job_cards = soup.find_all('article', class_='job-card')  # Fallback

            for card in job_cards:
                try:
                    # Use updated selectors from debug HTML
                    title_elem = card.find('h2', class_='job-teaser-list-item-styles__Title-sc-8450a8b5-4')
                    if not title_elem:
                        title_elem = card.find('h2', attrs={'data-testid': 'job-teaser-list-title'})
                    if not title_elem:
                        title_elem = card.find('h2', class_='headline-styles__Headline-sc-339d833d-0')

                    company_elem = card.find('p', class_='job-teaser-list-item-styles__Company-sc-8450a8b5-6')
                    if not company_elem:
                        company_elem = card.find('p', class_='kMQGeY')

                    location_elem = card.find('p', class_='job-teaser-list-item-styles__City-sc-8450a8b5-5')
                    if not location_elem:
                        location_elem = card.find('p', class_='cXxuab')

                    # Find the job link: first <a> with href starting with '/jobs/'
                    link_elem = None
                    for a in card.find_all('a', href=True):
                        if a['href'].startswith('/jobs/'):
                            link_elem = a
                            break
                    if not link_elem:
                        # fallback: just use the first <a>
                        links = card.find_all('a', href=True)
                        if links:
                            link_elem = links[0]

                    card_html = str(card)[:200]

                    if title_elem and company_elem and location_elem:
                        # Get job description by visiting the detail page
                        job_description = ''
                        job_link = 'https://www.xing.com' + link_elem.get('href') if link_elem else '#'
                        
                        if fetch_descriptions and job_link and job_link != '#':
                            try:
                                desc_response = self.session.get(job_link)
                                desc_response.raise_for_status()
                                desc_soup = BeautifulSoup(desc_response.content, 'html.parser')
                                
                                # Try multiple selectors for job description
                                desc_selectors = [
                                    'div[data-testid="job-description"]',
                                    'div.job-description',
                                    'div.description',
                                    'section[data-testid="job-description"]',
                                    'section.description',
                                    'div[class*="description"]',
                                    'section[class*="description"]',
                                    'div[data-at="job-description"]',
                                    'div[class*="content"]',
                                    'div[class*="text"]'
                                ]
                                
                                for desc_selector in desc_selectors:
                                    try:
                                        desc_elem = desc_soup.select_one(desc_selector)
                                        if desc_elem:
                                            job_description = desc_elem.get_text(strip=True)
                                            if job_description:
                                                break
                                    except:
                                        continue
                                
                                # If no description found, try to get any meaningful text content
                                if not job_description:
                                    main_content = desc_soup.find('main') or desc_soup.find('div', class_='main') or desc_soup.find('div', id='content')
                                    if main_content:
                                        job_description = main_content.get_text(strip=True)[:2000]  # Limit length
                                
                            except Exception as e:
                                pass
                        else:
                            job_description = ''
                        
                        job = {
                            'title': title_elem.get_text(strip=True),
                            'company': company_elem.get_text(strip=True),
                            'location': location_elem.get_text(strip=True),
                            'link': job_link,
                            'source': 'Xing',
                            'field': field,
                            'remote': self._detect_remote(title_elem.get_text() + " " + card.get_text()),
                            'description': job_description
                        }
                        jobs.append(job)
                except Exception as e:
                    continue
                    
        except Exception as e:
            pass
        
        return jobs
    
    def _search_stepstone(self, area: str, remote_preference: str, field: str, state: str = "", fetch_descriptions: bool = False) -> List[Dict]:
        """Search StepStone for student jobs."""
        jobs = []
        
        try:
            search_terms = f"{field}"
            location_param = state if state else area
            if not location_param or location_param.lower() == "other/any":
                location_param = "Deutschland"
            
            # Use a simpler StepStone URL pattern
            url = f"https://www.stepstone.de/jobs/{search_terms.replace(' ', '-')}/in-{location_param.replace(' ', '-')}"
            
            # Use Selenium for StepStone (like LinkedIn and Indeed)
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={self.ua.random}")
            chrome_options.binary_location = "/usr/bin/chromium"
            
            driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)
            
            try:
                # Execute script to remove webdriver property
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                
                driver.get(url)
                time.sleep(random.uniform(3, 5))  # Random delay
                
                # Wait for job listings to load
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "article[data-testid='job-item']"))
                    )
                except:
                    print("StepStone: No job listings found, trying alternative selectors")
                
                # Try multiple selectors for job cards
                job_cards = []
                selectors_to_try = [
                    "article[data-testid='job-item']",
                    "div[data-testid='job-item']",
                    "article.job-item",
                    "div.job-item",
                    "article[class*='job']",
                    "div[class*='job']"
                ]
                
                for selector in selectors_to_try:
                    try:
                        job_cards = driver.find_elements(By.CSS_SELECTOR, selector)
                        if job_cards:
                            break
                    except:
                        continue
                
                if not job_cards:
                    return jobs
                
                # Process job cards
                for card in job_cards[:10]:  # Limit to first 10
                    try:
                        # Try multiple selectors for each element
                        title_elem = None
                        company_elem = None
                        location_elem = None
                        link_elem = None
                        
                        # Title selectors
                        title_selectors = [
                            "a[data-testid='job-item-title']",
                            "h2[data-testid='job-item-title']",
                            "h3[data-testid='job-item-title']",
                            "a[class*='title']",
                            "h2[class*='title']",
                            "h3[class*='title']",
                            "a",
                            "h2",
                            "h3"
                        ]
                        
                        for selector in title_selectors:
                            try:
                                title_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Company selectors
                        company_selectors = [
                            "span[data-at='job-item-company-name']",
                            "span[class*='company']",
                            "div[class*='company']",
                            "p[class*='company']"
                        ]
                        
                        for selector in company_selectors:
                            try:
                                company_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Location selectors
                        location_selectors = [
                            "span[data-at='job-item-location']",
                            "span[class*='location']",
                            "div[class*='location']",
                            "p[class*='location']"
                        ]
                        
                        for selector in location_selectors:
                            try:
                                location_elem = card.find_element(By.CSS_SELECTOR, selector)
                                break
                            except:
                                continue
                        
                        # Link element (use title element if it's an anchor)
                        if title_elem and title_elem.tag_name == 'a':
                            link_elem = title_elem
                        else:
                            # Try to find any anchor tag
                            try:
                                link_elem = card.find_element(By.CSS_SELECTOR, "a")
                            except:
                                link_elem = None
                        
                        # Only create job if we have at least title and company
                        if title_elem and company_elem:
                            title_text = title_elem.text.strip() if title_elem else 'Unknown Title'
                            company_text = company_elem.text.strip() if company_elem else 'Unknown Company'
                            location_text = location_elem.text.strip() if location_elem else 'Unknown Location'
                            
                            href = link_elem.get_attribute('href') if link_elem else None
                            if href and not href.startswith('http'):
                                href = 'https://www.stepstone.de' + href
                            
                            # Get job description by visiting the detail page
                            job_description = ''
                            job_link = href if href else '#'
                            
                            if fetch_descriptions and job_link and job_link != '#':
                                try:
                                    desc_driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)
                                    desc_driver.get(job_link)
                                    time.sleep(random.uniform(2, 4))
                                    
                                    # Try multiple selectors for job description
                                    desc_selectors = [
                                        'div[data-testid="job-description"]',
                                        'div.job-description',
                                        'div.description',
                                        'section[data-testid="job-description"]',
                                        'section.description',
                                        'div[class*="description"]',
                                        'section[class*="description"]',
                                        'div[data-at="job-description"]',
                                        'div[class*="content"]',
                                        'div[class*="text"]',
                                        'div[data-testid="job-details"]',
                                        'div.job-details',
                                        'div[class*="details"]'
                                    ]
                                    
                                    for desc_selector in desc_selectors:
                                        try:
                                            desc_elem = desc_driver.find_element(By.CSS_SELECTOR, desc_selector)
                                            job_description = desc_elem.text.strip()
                                            if job_description:
                                                break
                                        except:
                                            continue
                                    
                                    # If no description found, try to get any meaningful text content
                                    if not job_description:
                                        try:
                                            main_content = desc_driver.find_element(By.CSS_SELECTOR, 'main') or desc_driver.find_element(By.CSS_SELECTOR, 'div[class*="main"]') or desc_driver.find_element(By.CSS_SELECTOR, 'div[id="content"]')
                                            if main_content:
                                                job_description = main_content.text.strip()[:2000]  # Limit length
                                        except:
                                            pass
                                    
                                    desc_driver.quit()
                                    
                                except Exception as e:
                                    pass
                            else:
                                job_description = ''
                            
                            job = {
                                'title': title_text,
                                'company': company_text,
                                'location': location_text,
                                'link': job_link,
                                'source': 'StepStone',
                                'field': field,
                                'remote': self._detect_remote(title_text + " " + card.text),
                                'description': job_description
                            }
                            jobs.append(job)
                        
                    except Exception as e:
                        continue
                        
            finally:
                driver.quit()
                
        except Exception as e:
            pass
        
        return jobs
    

    
    def _fetch_linkedin_description(self, job_link: str) -> str:
        """Fetch job description from LinkedIn job page."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={self.ua.random}")
            chrome_options.binary_location = "/usr/bin/chromium"
            
            driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)

            try:
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                driver.get(job_link)
                time.sleep(random.uniform(2, 4))
                # Debug: Save the HTML source for inspection
                with open('linkedin_debug.html', 'w', encoding='utf-8') as f:
                    f.write(driver.page_source)
                
                # Try to click "Show more" button to expand the full description
                try:
                    show_more_button = driver.find_element(By.CSS_SELECTOR, 'button.show-more-less-html__button--more')
                    if show_more_button and show_more_button.is_displayed():
                        show_more_button.click()
                        time.sleep(5)  # Wait longer for content to expand
                except:
                    pass  # Button not found or not clickable, continue anyway
                
                # Try multiple selectors for job description
                desc_selectors = [
                    'section.show-more-less-html',
                    'div.show-more-less-html__markup--clamp-after-5',
                    'div.show-more-less-html__markup',
                    'div.jobs-description-content__text--stretch',
                    'div.jobs-description-content__text',
                    'div.description__text',
                    'div.jobs-description__container',
                    'section.description',
                    'div.description',
                    'div[class*="description"]',
                    'section[class*="description"]',
                    'div[data-test-description]'
                ]
                
                for desc_selector in desc_selectors:
                    try:
                        desc_elem = driver.find_element(By.CSS_SELECTOR, desc_selector)
                        
                        # Try to get innerHTML first, then fall back to text
                        try:
                            job_description = desc_elem.get_attribute('innerHTML')
                            if job_description and len(job_description.strip()) > 0:
                                # Clean HTML tags from the description
                                soup = BeautifulSoup(job_description, 'html.parser')
                                job_description = soup.get_text(separator=' ', strip=True)
                                if job_description and len(job_description.strip()) > 0:
                                    return job_description
                        except:
                            pass
                        
                        # Fallback to text method
                        job_description = desc_elem.text.strip()
                        if job_description:
                            # Clean HTML tags from the description
                            soup = BeautifulSoup(job_description, 'html.parser')
                            job_description = soup.get_text(separator=' ', strip=True)
                            return job_description
                    except Exception as e:
                        continue
                
                return ''
                
            finally:
                driver.quit()
                
        except Exception as e:
            pass
            return ''
    
    def _fetch_xing_description(self, job_link: str) -> str:
        """Fetch job description from Xing job page."""
        try:
            response = self.session.get(job_link)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try multiple selectors for job description
            desc_selectors = [
                'div[data-testid="job-description"]',
                'div.job-description',
                'div.description',
                'section[data-testid="job-description"]',
                'section.description',
                'div[class*="description"]',
                'section[class*="description"]',
                'div[data-at="job-description"]',
                'div[class*="content"]',
                'div[class*="text"]'
            ]
            
            for desc_selector in desc_selectors:
                try:
                    desc_elem = soup.select_one(desc_selector)
                    if desc_elem:
                        job_description = desc_elem.get_text(strip=True)
                        if job_description:
                            return job_description
                except:
                    continue
            
            # If no description found, try to get any meaningful text content
            main_content = soup.find('main') or soup.find('div', class_='main') or soup.find('div', id='content')
            if main_content:
                return main_content.get_text(strip=True)[:2000]  # Limit length
            
            return ''
            
        except Exception as e:
            pass
            return ''
    
    def _fetch_stepstone_description(self, job_link: str) -> str:
        """Fetch job description from StepStone job page."""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument(f"--user-agent={self.ua.random}")
            chrome_options.binary_location = "/usr/bin/chromium"
            
            driver = webdriver.Chrome(service=Service(self.chromedriver_path), options=chrome_options)

            try:
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                driver.get(job_link)
                time.sleep(random.uniform(2, 4))
                
                # Try multiple selectors for job description
                desc_selectors = [
                    'div[data-testid="job-description"]',
                    'div.job-description',
                    'div.description',
                    'section[data-testid="job-description"]',
                    'section.description',
                    'div[class*="description"]',
                    'section[class*="description"]',
                    'div[data-at="job-description"]',
                    'div[class*="content"]',
                    'div[class*="text"]',
                    'div[data-testid="job-details"]',
                    'div.job-details',
                    'div[class*="details"]'
                ]
                
                for desc_selector in desc_selectors:
                    try:
                        desc_elem = driver.find_element(By.CSS_SELECTOR, desc_selector)
                        job_description = desc_elem.text.strip()
                        if job_description:
                            return job_description
                    except:
                        continue
                
                # If no description found, try to get any meaningful text content
                try:
                    main_content = driver.find_element(By.CSS_SELECTOR, 'main') or driver.find_element(By.CSS_SELECTOR, 'div[class*="main"]') or driver.find_element(By.CSS_SELECTOR, 'div[id="content"]')
                    if main_content:
                        return main_content.text.strip()[:2000]  # Limit length
                except:
                    pass
                
                return ''
                
            finally:
                driver.quit()
                
        except Exception as e:
            pass
            return ''
    
    def _detect_remote(self, text: str) -> str:
        """Detect if a job is remote based on text content."""
        text_lower = text.lower()
        remote_keywords = ['remote', 'home office', 'homeoffice', 'telecommute', 'virtual']
        onsite_keywords = ['onsite', 'on-site', 'office', 'location']
        
        if any(keyword in text_lower for keyword in remote_keywords):
            return 'remote'
        elif any(keyword in text_lower for keyword in onsite_keywords):
            return 'onsite'
        else:
            return 'unknown'
    
 