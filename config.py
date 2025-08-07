#!/usr/bin/env python3
"""
Configuration file for the German Student Job Finder
"""

import os



# Flask Configuration
FLASK_SECRET_KEY = os.environ.get('FLASK_SECRET_KEY', 'your-secret-key-here')
FLASK_DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'

# Job Search Configuration
MAX_JOBS_PER_SOURCE = 10
SEARCH_DELAY_MIN = 1  # seconds
SEARCH_DELAY_MAX = 3  # seconds

# Supported Job Sources
JOB_SOURCES = [
    'LinkedIn',
    'Indeed', 
    'Xing',
    'StepStone',
    'Glassdoor'
]

# Supported Fields
SUPPORTED_FIELDS = [
    'Data Science',
    'Machine Learning',
    'NLP',
    'Software Engineering',
    'Web Development',
    'Mobile Development',
    'DevOps',
    'Cybersecurity',
    'Business Intelligence',
    'Marketing',
    'Finance',
    'HR',
    'Sales',
    'Research'
]

# German Cities for suggestions
GERMAN_CITIES = [
    'Berlin',
    'Munich',
    'Hamburg',
    'Frankfurt',
    'Cologne',
    'Stuttgart',
    'Düsseldorf',
    'Dortmund',
    'Essen',
    'Leipzig',
    'Bremen',
    'Dresden',
    'Hannover',
    'Nuremberg',
    'Duisburg',
    'Bochum',
    'Wuppertal',
    'Bielefeld',
    'Bonn',
    'Mannheim'
] 