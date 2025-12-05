# LearnQuest - Educational Platform
# Main application file

from flask import Flask, render_template, redirect, url_for, session, flash, request

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Import blueprints
from endpoints.auth import auth_bp
from endpoints.dashboard import dashboard_bp
from endpoints.subjects import subject_bp
from endpoints.qcm import qcm_bp

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(subject_bp)
app.register_blueprint(qcm_bp)


# Gemini-style compliance: Print page size in KB
@app.after_request
def print_page_size(response):
    """Log page size in KB for Gemini-style compliance verification"""
    if response.content_type and 'text/html' in response.content_type:
        size_kb = len(response.get_data()) / 1024
        print(f"[PAGE_SIZE] {request.path}: {size_kb:.2f} KB")
    return response


@app.route('/')
def index():
    """Homepage - redirects to appropriate dashboard or login"""
    if 'username' in session:
        if session.get('role') == 'teacher':
            return redirect(url_for('dashboard.teacher_dashboard'))
        else:
            return redirect(url_for('dashboard.student_dashboard'))
    return redirect(url_for('auth.login'))


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('login.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    flash('An internal error occurred. Please try again.', 'danger')
    return redirect(url_for('index')), 500

if __name__ == '__main__':
      app.run(host="0.0.0.0", port=5000, debug=True)
