"""
Authentication endpoints: login, logout
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from utils.helpers import get_users

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login page - handles both GET and POST in single request"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = get_users()
        user = next((u for u in users if u['username'] == username), None)
        
        if user and user['password'] == password:  # In production, use check_password_hash
            session['username'] = username
            session['role'] = user['role']
            flash(f'Bienvenue, {username}!', 'success')
            
            if user['role'] == 'teacher':
                return redirect(url_for('dashboard.teacher_dashboard'))
            else:
                return redirect(url_for('dashboard.student_dashboard'))
        else:
            flash('Nom d\'utilisateur ou mot de passe invalide.', 'danger')
            return render_template('login.html')
    
    # GET request
    if 'username' in session:
        return redirect(url_for('main.index'))
    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    """Logout user"""
    username = session.get('username')
    session.clear()
    flash(f'Vous avez été déconnecté avec succès.', 'info')
    return redirect(url_for('auth.login'))
