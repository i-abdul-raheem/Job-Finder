#!/usr/bin/env python3
"""
German Student Job Finder Web App

A Flask web application that finds student jobs in Germany.
"""

import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_file, Response, stream_with_context, session, redirect, url_for, flash
from werkzeug.utils import secure_filename
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from job_scraper import JobScraper
from job_filter import JobFilter
from models import User
from ats_scorer import ATSScorer
from file_processor import FileProcessor
from config import FLASK_SECRET_KEY, FLASK_DEBUG

import time

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Initialize components
scraper = JobScraper()
job_filter = JobFilter()
ats_scorer = ATSScorer()
file_processor = FileProcessor()

@app.route('/')
@login_required
def index():
    """Main page with job search form."""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill in all fields', 'error')
            return render_template('login.html')
        
        user = User.get_by_email(email)
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not name or not email or not password or not confirm_password:
            flash('Please fill in all fields', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('signup.html')
        
        user, error = User.create_user(email, name, password)
        if user:
            login_user(user)
            flash('Account created successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash(error, 'error')
    
    return render_template('signup.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        
        if not email:
            flash('Please enter your email address', 'error')
            return render_template('forgot_password.html')
        
        user = User.get_by_email(email)
        if user:
            # In a real application, you would send an email here
            # For now, we'll just show a message
            token = User.create_password_reset_token(email)
            reset_url = url_for('reset_password', token=token, _external=True)
            flash(f'Password reset link: {reset_url}', 'info')
        else:
            flash('Email not found', 'error')
    
    return render_template('forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    reset_data = User.verify_password_reset_token(token)
    if not reset_data:
        flash('Invalid or expired reset token', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not password or not confirm_password:
            flash('Please fill in all fields', 'error')
            return render_template('reset_password.html', token=token)
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('reset_password.html', token=token)
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long', 'error')
            return render_template('reset_password.html', token=token)
        
        success, message = User.reset_password(token, password)
        if success:
            flash('Password reset successful! Please log in with your new password.', 'success')
            return redirect(url_for('login'))
        else:
            flash(message, 'error')
    
    return render_template('reset_password.html', token=token)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/upload_resume', methods=['POST'])
@login_required
def upload_resume():
    """Upload a resume for the current user."""
    try:
        if 'resume' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        # Check file type
        allowed_extensions = {'pdf', 'doc', 'docx'}
        if not file.filename.lower().endswith(tuple('.' + ext for ext in allowed_extensions)):
            return jsonify({'success': False, 'error': 'Only PDF, DOC, and DOCX files are allowed'})
        
        # Check file size (max 5MB)
        file_data = file.read()
        if len(file_data) > 5 * 1024 * 1024:
            return jsonify({'success': False, 'error': 'File size must be less than 5MB'})
        
        # Secure filename
        filename = secure_filename(file.filename)
        
        # Update user's resume info in database
        success, message = current_user.upload_resume(file_data, filename)
        
        if success:
            return jsonify({'success': True, 'message': message, 'filename': filename})
        else:
            return jsonify({'success': False, 'error': message})
            
    except Exception as e:
        return jsonify({'success': False, 'error': f'Upload failed: {str(e)}'})

@app.route('/remove_resume', methods=['POST'])
@login_required
def remove_resume():
    """Remove the current user's resume."""
    try:
        if not current_user.resume_filename:
            return jsonify({'success': False, 'error': 'No resume to remove'})
        
        # Update database (this will also remove from GridFS)
        success, message = current_user.remove_resume()
        
        if success:
            return jsonify({'success': True, 'message': message})
        else:
            return jsonify({'success': False, 'error': message})
            
    except Exception as e:
        return jsonify({'success': False, 'error': f'Remove failed: {str(e)}'})

@app.route('/download_resume')
@login_required
def download_resume():
    """Download the current user's resume."""
    try:
        if not current_user.resume_filename:
            return jsonify({'success': False, 'error': 'No resume to download'})
        
        # Get file from GridFS
        resume_file = current_user.get_resume_file()
        if not resume_file:
            return jsonify({'success': False, 'error': 'Resume file not found'})
        
        return send_file(
            resume_file,
            as_attachment=True,
            download_name=current_user.resume_filename
        )
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'Download failed: {str(e)}'})

@app.route('/preview_resume')
@login_required
def preview_resume():
    """Get resume content for preview."""
    try:
        if not current_user.resume_filename:
            return jsonify({'success': False, 'error': 'No resume to preview'})
        
        # Get file from GridFS
        resume_file = current_user.get_resume_file()
        if not resume_file:
            return jsonify({'success': False, 'error': 'Resume file not found'})
        
        # Read file content
        file_content = resume_file.read()
        
        # Determine content type based on file extension
        filename = current_user.resume_filename.lower()
        if filename.endswith('.pdf'):
            content_type = 'application/pdf'
        elif filename.endswith('.doc'):
            content_type = 'application/msword'
        elif filename.endswith('.docx'):
            content_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        else:
            content_type = 'application/octet-stream'
        
        # Return file content as base64 for preview
        import base64
        encoded_content = base64.b64encode(file_content).decode('utf-8')
        
        return jsonify({
            'success': True,
            'filename': current_user.resume_filename,
            'content': encoded_content,
            'content_type': content_type
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': f'Preview failed: {str(e)}'})

@app.route('/search', methods=['POST'])
@login_required
def search_jobs():
    """Search for jobs based on user criteria."""
    try:
        data = request.get_json()
        
        # Extract search parameters
        area = data.get('area', '')
        remote_preference = data.get('remote', 'any')
        field = data.get('field', '')
        state = data.get('state', '')
        
        # Search for jobs
        jobs = scraper.search_all_sources(area, remote_preference, field, state, fetch_descriptions=False)
        
        return jsonify({
            'success': True,
            'jobs': jobs,
            'count': len(jobs)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500



@app.route('/fetch_job_description', methods=['POST'])
@login_required
def fetch_job_description():
    """Fetch job description for a specific job and calculate ATS score."""
    data = request.get_json()
    job_link = data.get('job_link')
    source = data.get('source')
    
    if not job_link or not source:
        return jsonify({'error': 'Missing job link or source'}), 400
    
    try:
        # Fetch job description based on source
        if source == 'LinkedIn':
            description = scraper._fetch_linkedin_description(job_link)
        elif source == 'Xing':
            description = scraper._fetch_xing_description(job_link)
        elif source == 'StepStone':
            description = scraper._fetch_stepstone_description(job_link)
        else:
            return jsonify({'error': 'Source not supported for description fetching'}), 400
        
        # Calculate ATS score if user has uploaded resume
        ats_score = None
        ats_analysis = None
        
        if current_user.resume_filename:
            try:
                # Get resume content
                resume_file = current_user.get_resume_file()
                if resume_file:
                    import requests
                    files = {
                        'resume_file': (current_user.resume_filename, resume_file, 'application/octet-stream')
                    }
                    data = {
                        'job_description': description
                    }
                    ats_api_url = 'http://localhost:8002/calculate-ats-score-file'
                    response = requests.post(ats_api_url, files=files, data=data, timeout=60)
                    if response.status_code == 200:
                        ats_result = response.json()
                        ats_score = ats_result.get('overall_score')
                        ats_analysis = ats_result.get('analysis', {})
                    else:
                        print(f"ATS API error: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"Error calculating ATS score: {e}")
                # Continue without ATS score if there's an error
        
        return jsonify({
            'description': description,
            'ats_score': ats_score,
            'ats_analysis': ats_analysis
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@app.route('/export_jobs', methods=['POST'])
def export_jobs():
    """Export jobs to JSON file."""
    try:
        data = request.get_json()
        jobs = data.get('jobs', [])
        
        # Create export filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"german_student_jobs_{timestamp}.json"
        
        # Save to file
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        
        return send_file(filename, as_attachment=True)
        
    except Exception as e:
        print(f"Error exporting jobs: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/search_stream', methods=['POST'])
@login_required
def search_jobs_stream():
    """Stream job results as each platform finishes (SSE)."""
    data = request.get_json()
    area = data.get('area', '')
    remote_preference = data.get('remote', 'any')
    field = data.get('field', '')
    state = data.get('state', '')

    def event_stream():
        sources = [
            ('LinkedIn', scraper._search_linkedin),
            # ('Indeed', scraper._search_indeed),  # Skipped as requested
            ('Xing', scraper._search_xing),
            ('StepStone', scraper._search_stepstone)
        ]
        all_jobs = []
        
        for name, func in sources:
            try:
                # Send "searching" status
                searching_payload = json.dumps({
                    'platform': name,
                    'status': 'searching',
                    'done': False
                })
                yield f"data: {searching_payload}\n\n"
                
                # Execute the search
                jobs = func(area, remote_preference, field, state, fetch_descriptions=False)
                all_jobs.extend(jobs)
                
                # Send completion status with results
                payload = json.dumps({
                    'platform': name,
                    'jobs': jobs,
                    'all_jobs': all_jobs,
                    'status': 'completed',
                    'done': False
                })
                yield f"data: {payload}\n\n"
                
                time.sleep(0.5)  # Small delay for UX
                
            except Exception as e:
                # Send error status
                error_payload = json.dumps({
                    'platform': name,
                    'jobs': [],
                    'error': str(e),
                    'status': 'error',
                    'done': False
                })
                yield f"data: {error_payload}\n\n"
        
        # Signal done
        yield f"data: {json.dumps({'done': True})}\n\n"

    return Response(stream_with_context(event_stream()), mimetype='text/event-stream')

@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    app.run(debug=FLASK_DEBUG, host='0.0.0.0', port=8080) 