// German Student Job Finder - Frontend JavaScript

let currentJobs = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

async function initializeApp() {
    // Check resume status
    await checkResumeStatus();
    
    // Set up form submission
    const searchForm = document.getElementById('searchForm');
    searchForm.addEventListener('submit', handleSearch);
    
    // Set up export button
    const exportBtn = document.getElementById('exportBtn');
    exportBtn.addEventListener('click', handleExport);
}

async function handleSearch(event) {
    event.preventDefault();
    
    // Get form data
    const formData = new FormData(event.target);
    const searchData = {
        area: formData.get('area'),
        remote: formData.get('remote'),
        field: formData.get('field'),
        state: formData.get('state')
    };
    
    // Validate form: require at least area or state, and field
    if (!searchData.field) {
        showAlert('Please select a field.', 'warning');
        return;
    }
    
    if (!searchData.area && !searchData.state) {
        showAlert('Please select either an area/city or a state.', 'warning');
        return;
    }
    
    // Show search ad
    if (typeof showSearchAd === 'function') {
        showSearchAd();
    }
    
    // Show progress bar
    showProgress(true);
    resetProgress();
    
    try {
        // Use streaming search for better UX
        const response = await fetch('/search_stream', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(searchData)
        });
        
        if (!response.ok) {
            throw new Error('Search request failed');
        }
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';
        
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop(); // Keep incomplete line in buffer
            
            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    try {
                        const data = JSON.parse(line.slice(6));
                        handleStreamData(data);
                    } catch (e) {
                        // console.error('Error parsing stream data:', e);
                    }
                }
            }
        }
        
    } catch (error) {
        // console.error('Search error:', error);
        showAlert('An error occurred while searching for jobs.', 'danger');
    } finally {
        showProgress(false);
    }
}

function handleStreamData(data) {
    if (data.done) {
        // Search completed
        updateProgress(100, 'Search completed!');
        setTimeout(() => {
            showProgress(false);
        }, 1000);
        return;
    }
    
    if (data.platform) {
        if (data.status === 'searching') {
            // Platform started searching
            updatePlatformStatus(data.platform, 'searching');
        } else if (data.status === 'completed') {
            // Platform finished searching
            updatePlatformStatus(data.platform, 'completed', data.jobs ? data.jobs.length : 0);
            updateProgress();
            
            // Update jobs if we have them
            if (data.all_jobs) {
                currentJobs = data.all_jobs;
                displayJobs(data.all_jobs);
            }
        } else if (data.status === 'error') {
            // Platform encountered an error
            updatePlatformStatus(data.platform, 'error');
            updateProgress();
        }
    }
}

function resetProgress() {
    // Reset progress bar
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    progressBar.style.width = '0%';
    progressBar.setAttribute('aria-valuenow', '0');
    progressText.textContent = '0%';
    
    // Reset platform status
    const platforms = ['LinkedIn', 'Xing', 'StepStone']; // Indeed skipped
    platforms.forEach(platform => {
        updatePlatformStatus(platform, 'waiting');
    });
}

function updateProgress(percentage = null, text = null) {
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    
    if (percentage !== null) {
        progressBar.style.width = percentage + '%';
        progressBar.setAttribute('aria-valuenow', percentage);
    }
    
    if (text !== null) {
        progressText.textContent = text;
    } else {
        // Calculate percentage based on completed platforms
        const completedPlatforms = document.querySelectorAll('.platform-item.completed').length;
        const totalPlatforms = 3; // Indeed skipped
        const percentage = Math.round((completedPlatforms / totalPlatforms) * 100);
        progressBar.style.width = percentage + '%';
        progressBar.setAttribute('aria-valuenow', percentage);
        progressText.textContent = percentage + '%';
    }
}

function updatePlatformStatus(platform, status, jobCount = 0) {
    const platformItem = document.querySelector(`[data-platform="${platform}"]`);
    if (!platformItem) return;
    
    // Remove existing status classes
    platformItem.classList.remove('searching', 'completed', 'error', 'waiting');
    platformItem.classList.add(status);
    
    const icon = platformItem.querySelector('i');
    const badge = platformItem.querySelector('.badge');
    
    switch (status) {
        case 'waiting':
            icon.className = 'fas fa-circle text-muted';
            badge.className = 'badge bg-secondary ms-2';
            badge.textContent = 'Waiting...';
            break;
        case 'searching':
            icon.className = 'fas fa-spinner fa-spin text-primary';
            badge.className = 'badge bg-primary ms-2';
            badge.textContent = 'Searching...';
            break;
        case 'completed':
            icon.className = 'fas fa-check-circle text-success';
            badge.className = 'badge bg-success ms-2';
            badge.textContent = jobCount > 0 ? `${jobCount} jobs` : 'No jobs';
            break;
        case 'error':
            icon.className = 'fas fa-exclamation-circle text-danger';
            badge.className = 'badge bg-danger ms-2';
            badge.textContent = 'Error';
            break;
    }
}

function displayJobs(jobs) {
    const resultsSection = document.getElementById('resultsSection');
    const jobResults = document.getElementById('jobResults');
    const jobCount = document.getElementById('jobCount');
    
    // Show results ad when jobs are displayed
    if (window.adManager && jobs.length > 0) {
        window.adManager.showResultsAd();
    }
    
    // Update job count
    jobCount.textContent = `${jobs.length} jobs found`;
    
    // Clear previous results
    jobResults.innerHTML = '';
    
    if (jobs.length === 0) {
        jobResults.innerHTML = `
            <div class="col-12">
                <div class="alert alert-info text-center">
                    <i class="fas fa-info-circle"></i> No jobs found matching your criteria.
                    <br>Try adjusting your search parameters.
                </div>
            </div>
        `;
    } else {
        // Display each job
        jobs.forEach((job, index) => {
            const jobCard = createJobCard(job, index);
            jobResults.appendChild(jobCard);
        });
    }
    
    // Show results section
    resultsSection.style.display = 'block';
}

function createJobCard(job, index) {
    const col = document.createElement('div');
    col.className = 'col-md-6 col-lg-4 mb-4';
    
    // Add animation delay for staggered effect
    col.style.animationDelay = `${index * 0.1}s`;
    col.classList.add('fade-in-up');
    
    const sourceClass = job.source.toLowerCase();
    const remoteClass = job.remote.toLowerCase();
    
    // Get platform icon
    const platformIcons = {
        'linkedin': 'fab fa-linkedin',
        'indeed': 'fas fa-search',
        'xing': 'fas fa-briefcase',
        'stepstone': 'fas fa-building'
    };
    
    const platformIcon = platformIcons[sourceClass] || 'fas fa-briefcase';
    
    col.innerHTML = `
        <div class="job-card" style="position: relative;">
            <div class="job-card-header">
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <div class="flex-grow-1">
                        <h5 class="job-title mb-1">${escapeHtml(job.title)}</h5>
                        <div class="job-company mb-2">
                            <i class="fas fa-building me-2"></i>${escapeHtml(job.company)}
                        </div>
                        <div class="job-location">
                            <i class="fas fa-map-marker-alt me-2"></i>${escapeHtml(job.location)}
                        </div>
                    </div>
                    <div class="text-end">
                        <i class="${platformIcon} fa-2x text-primary"></i>
                    </div>
                </div>
            </div>
            <div class="job-card-body">
                <div class="job-meta">
                    <span class="job-meta-item">
                        <i class="fas fa-globe me-1"></i>${job.source}
                    </span>
                    <span class="job-meta-item">
                        <i class="fas fa-laptop-house me-1"></i>${job.remote}
                    </span>
                </div>
                <div class="job-actions">
                    <div class="d-flex gap-2">
                        <a href="${job.link}" target="_blank" class="btn btn-primary btn-sm">
                            <i class="fas fa-external-link-alt me-1"></i>Apply Now
                        </a>
                        ${hasResume ? `<button onclick="fetchJobDescription('${job.link}', '${job.source}', this)" class="btn btn-outline-secondary btn-sm">
                            <i class="fas fa-chart-line me-1"></i>Get ATS Score
                        </button>` : ''}
                    </div>
                </div>
                <div class="job-description mt-3" id="description-${btoa(job.link).replace(/[^a-zA-Z0-9]/g, '')}" style="display: none;">
                    <div class="description-content"></div>
                </div>
            </div>
        </div>
    `;
    
    return col;
}

async function handleExport() {
    if (currentJobs.length === 0) {
        showAlert('No jobs to export.', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/export_jobs', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ jobs: currentJobs })
        });
        
        if (response.ok) {
            // Create download link
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `german_student_jobs_${new Date().toISOString().slice(0, 10)}.json`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            showAlert('Jobs exported successfully!', 'success');
        } else {
            showAlert('Error exporting jobs.', 'danger');
        }
        
    } catch (error) {
        // console.error('Export error:', error);
        showAlert('An error occurred while exporting jobs.', 'danger');
    }
}

function copyCoverLetter() {
    const content = document.getElementById('coverLetterContent');
    const text = content.textContent || content.innerText;
    
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Cover letter copied to clipboard!', 'success');
    }).catch(() => {
        showAlert('Failed to copy cover letter.', 'danger');
    });
}

function showProgress(show) {
    const progress = document.getElementById('loadingProgress');
    const resultsSection = document.getElementById('resultsSection');
    
    if (show) {
        progress.style.display = 'block';
        resultsSection.style.display = 'none';
    } else {
        progress.style.display = 'none';
    }
}

function showAlert(message, type) {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert with modern styling
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'danger' ? 'danger' : type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px; max-width: 400px;';
    alertDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <div class="flex-grow-1">
                ${message}
            </div>
            <button type="button" class="btn-close ms-2" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Global variable to track resume upload status
let hasResume = false;

// Function to check resume status
async function checkResumeStatus() {
    try {
        const response = await fetch('/preview_resume');
        if (response.ok) {
            const data = await response.json();
            hasResume = data.success === true;
        } else {
            hasResume = false;
        }
    } catch (error) {
        hasResume = false;
    }
}

// Function to update resume status (called after upload/remove)
function updateResumeStatus(uploaded) {
    hasResume = uploaded;
    // Refresh job cards if they exist
    if (currentJobs && currentJobs.length > 0) {
        displayJobs(currentJobs);
    }
}

// Global function for copy cover letter (called from HTML)
window.copyCoverLetter = copyCoverLetter;

// Global function to update resume status
window.updateResumeStatus = updateResumeStatus;

// Global function for fetching job description
window.fetchJobDescription = async function(jobLink, source, button) {
    const descriptionId = `description-${btoa(jobLink).replace(/[^a-zA-Z0-9]/g, '')}`;
    const descriptionDiv = document.getElementById(descriptionId);
    const contentDiv = descriptionDiv.querySelector('.description-content');
    
    // Show description area
    descriptionDiv.style.display = 'block';
    contentDiv.style.display = 'none';
    button.disabled = true;
    button.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Calculating ATS...';
    
    try {
        const response = await fetch('/fetch_job_description', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                job_link: jobLink,
                source: source
            })
        });
        
        const data = await response.json();
        
        if (response.ok && data.description) {
            // Show the description and ATS score
            let atsSection = '';
            if (data.ats_score !== null && data.ats_score !== undefined) {
                const scoreColor = data.ats_score >= 80 ? 'success' : data.ats_score >= 60 ? 'warning' : 'danger';
                const scoreIcon = data.ats_score >= 80 ? 'fa-check-circle' : data.ats_score >= 60 ? 'fa-exclamation-triangle' : 'fa-times-circle';
                
                atsSection = `
                    <div class="ats-gauge" style="position: absolute; top: 10px; right: 10px; z-index: 10;">
                        <div class="gauge-container" style="
                            width: 60px; 
                            height: 60px; 
                            border-radius: 50%; 
                            background: conic-gradient(
                                ${scoreColor === 'success' ? '#198754' : scoreColor === 'warning' ? '#ffc107' : '#dc3545'} 0deg ${data.ats_score * 3.6}deg, 
                                #e9ecef ${data.ats_score * 3.6}deg 360deg
                            );
                            display: flex;
                            align-items: center;
                            justify-content: center;
                            position: relative;
                            box-shadow: 0 2px 8px rgba(0,0,0,0.2);
                        ">
                            <div style="
                                width: 45px; 
                                height: 45px; 
                                border-radius: 50%; 
                                background: white; 
                                display: flex; 
                                align-items: center; 
                                justify-content: center;
                                font-weight: bold;
                                font-size: 12px;
                                color: ${scoreColor === 'success' ? '#198754' : scoreColor === 'warning' ? '#ffc107' : '#dc3545'};
                            ">
                                ${Math.round(data.ats_score)}
                            </div>
                        </div>
                        <div style="
                            text-align: center; 
                            font-size: 10px; 
                            font-weight: bold; 
                            color: ${scoreColor === 'success' ? '#198754' : scoreColor === 'warning' ? '#ffc107' : '#dc3545'};
                            margin-top: 2px;
                        ">
                            ATS
                        </div>
                    </div>
                `;
            }
            
            // Replace the button with the ATS meter
            button.outerHTML = atsSection;
            // Show ATS ad after rendering the ATS score
            if (typeof showATSAd === 'function') {
                showATSAd();
            }
        } else {
            button.innerHTML = '<i class="fas fa-chart-line me-1"></i>Get ATS Score';
            button.className = 'btn btn-outline-secondary btn-sm';
            button.disabled = false;
        }
        
    } catch (error) {
        // console.error('Error fetching job description:', error);
        button.innerHTML = '<i class="fas fa-chart-line me-1"></i>Get ATS Score';
        button.className = 'btn btn-outline-secondary btn-sm';
        button.disabled = false;
    }
}; 