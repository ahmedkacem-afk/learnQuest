"""
Dashboard endpoints: student and teacher dashboards
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from utils.decorators import login_required, teacher_required
from utils.helpers import (
    get_subjects, get_announcements, get_achievements,
    save_announcements, get_users, get_subjects_data, get_subject_qcms
)

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def dashboard_root():
    """Redirect to the appropriate dashboard based on the user's role."""
    if session.get('role') == 'teacher':
        return redirect(url_for('dashboard.teacher_dashboard'))
    return redirect(url_for('dashboard.student_dashboard'))


@dashboard_bp.route('/student')
@login_required
def student_dashboard():
    """Student dashboard - single request loads all necessary data"""
    if session.get('role') != 'student':
        return redirect(url_for('dashboard.teacher_dashboard'))
    
    username = session.get('username')
    subjects = get_subjects()
    announcements = get_announcements()
    achievements = get_achievements()
    user_achievements = achievements.get(username, {'points': 0, 'badges': []})
    
    return render_template('student_dashboard.html',
                         username=username,
                         subjects=subjects,
                         announcements=announcements,
                         points=user_achievements.get('points', 0),
                         badges=user_achievements.get('badges', []))


@dashboard_bp.route('/teacher', methods=['GET', 'POST'])
@teacher_required
def teacher_dashboard():
    """Teacher dashboard - handles announcement creation and display"""
    if request.method == 'POST':
        # Handle announcement creation
        announcement_text = request.form.get('announcement')
        if announcement_text:
            announcements = get_announcements()
            new_announcement = {
                'text': announcement_text,
                'author': session.get('username'),
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            announcements.append(new_announcement)
            save_announcements(announcements)
            flash('Announcement posted successfully!', 'success')
        return redirect(url_for('dashboard.teacher_dashboard'))
    
    # GET request
    username = session.get('username')
    subjects = get_subjects_data()
    announcements = get_announcements()
    users = get_users()
    students = [u for u in users if u['role'] == 'student']

    # Compute teacher-specific stats
    my_subjects = [s for s in subjects if s.get('teacher') == username]
    total_qcms = sum(len(get_subject_qcms(s.get('name'))) for s in my_subjects)
    
    return render_template('teacher_dashboard.html',
                         username=username,
                         subjects=subjects,
                         announcements=announcements,
                         students=students,
                         my_subjects=my_subjects,
                         total_qcms=total_qcms)
