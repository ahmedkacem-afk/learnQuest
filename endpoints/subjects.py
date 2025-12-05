"""
Subject endpoints: subject pages and resources
"""
from flask import Blueprint, render_template, redirect, url_for, session, flash, request, send_file
from utils.decorators import login_required, teacher_required
from utils.helpers import (get_subjects, get_subjects_data, get_subject_by_name, 
                           get_subject_qcms, get_subject_resources, 
                           add_subject, delete_subject, update_subject, SUBJECTS_DIR)
import os
from werkzeug.utils import secure_filename

# Allowed resource file types (extensions and MIME prefixes)
ALLOWED_EXTENSIONS = {
    'pdf', 'txt', 'doc', 'docx', 'ppt', 'pptx', 'xls', 'xlsx', 'png', 'jpg', 'jpeg'
}
ALLOWED_MIME_PREFIXES = {
    'application/pdf',
    'text/plain',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.ms-powerpoint',
    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'image/png',
    'image/jpeg'
}


def validate_resource_file(file_storage):
    """Validate uploaded resource by extension and MIME type."""
    filename = secure_filename(file_storage.filename or '')
    if not filename:
        return False, 'Invalid filename.'
    if '.' not in filename:
        return False, 'File must include an extension.'

    ext = filename.rsplit('.', 1)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed_list = ', '.join(sorted(ALLOWED_EXTENSIONS))
        return False, f'File type .{ext} not allowed. Allowed types: {allowed_list}.'

    mimetype = (file_storage.mimetype or '').lower()
    if mimetype and not any(mimetype.startswith(prefix) for prefix in ALLOWED_MIME_PREFIXES):
        return False, 'File MIME type not allowed for resources.'

    return True, filename

subject_bp = Blueprint('subject', __name__, url_prefix='/subject')


@subject_bp.route('/')
@login_required
def list_subjects():
    """List all subjects"""
    subjects = get_subjects_data()
    role = session.get('role')
    
    # Teachers see only their subjects, students see all
    if role == 'teacher':
        username = session.get('username')
        subjects = [s for s in subjects if s.get('teacher') == username]
    
    return render_template('subjects_list.html', subjects=subjects, role=role)


@subject_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_subject():
    """Create a new subject (teachers only)"""
    if session.get('role') != 'teacher':
        flash('Seuls les enseignants peuvent créer des matières.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        
        if not name:
            flash('Le nom de la matière est requis.', 'danger')
            return render_template('subject_create.html')
        
        # Check if subject already exists
        if get_subject_by_name(name):
            flash('Cette matière existe déjà.', 'danger')
            return render_template('subject_create.html')
        
        try:
            add_subject(name, description, session.get('username'))
            flash(f'Matière "{name}" créée avec succès!', 'success')
            return redirect(url_for('subject.view_subject', subject_name=name))
        except Exception as e:
            flash(f'Erreur lors de la création de la matière: {str(e)}', 'danger')
            return render_template('subject_create.html')
    
    return render_template('subject_create.html')


@subject_bp.route('/<subject_name>')
@login_required
def view_subject(subject_name):
    """Subject page - displays QCMs and resources for a subject"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    qcms = get_subject_qcms(subject_name)
    resources = get_subject_resources(subject_name)
    is_teacher = session.get('role') == 'teacher'
    is_owner = session.get('username') == subject.get('teacher')
    
    return render_template('subject.html',
                         subject=subject,
                         qcms=qcms,
                         resources=resources,
                         role=session.get('role'),
                         is_owner=is_owner)


@subject_bp.route('/<subject_name>/edit', methods=['GET', 'POST'])
@login_required
def edit_subject(subject_name):
    """Edit subject (teachers only, owner only)"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    if session.get('username') != subject.get('teacher'):
        flash('Seul le propriétaire peut modifier cette matière.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    if request.method == 'POST':
        description = request.form.get('description', '').strip()
        try:
            update_subject(subject_name, description)
            flash(f'Matière "{subject_name}" mise à jour avec succès!', 'success')
            return redirect(url_for('subject.view_subject', subject_name=subject_name))
        except Exception as e:
            flash(f'Erreur lors de la mise à jour: {str(e)}', 'danger')
    
    return render_template('subject_edit.html', subject=subject)


@subject_bp.route('/<subject_name>/delete', methods=['POST'])
@login_required
def delete_subject_route(subject_name):
    """Delete subject (teachers only, owner only)"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    if session.get('username') != subject.get('teacher'):
        flash('Seul le propriétaire peut supprimer cette matière.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    try:
        delete_subject(subject_name)
        flash(f'Matière "{subject_name}" supprimée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    
    return redirect(url_for('subject.list_subjects'))


@subject_bp.route('/<subject_name>/resources')
@login_required
def view_resources(subject_name):
    """Resources page for a subject"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    resources = get_subject_resources(subject_name)
    
    return render_template('resources.html',
                         subject=subject,
                         resources=resources,
                         is_owner=session.get('username') == subject.get('teacher'))


@subject_bp.route('/<subject_name>/resources/upload', methods=['POST'])
@login_required
def upload_resource(subject_name):
    """Upload a resource file for a subject (teachers only, owner only)"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    if session.get('role') != 'teacher' or session.get('username') != subject.get('teacher'):
        flash('Seul le propriétaire peut télécharger des ressources.', 'danger')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))
    
    if 'file' not in request.files:
        flash('Aucun fichier sélectionné.', 'warning')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('Aucun fichier sélectionné.', 'warning')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))
    
    if not file:
        flash('Fichier invalide.', 'danger')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))

    is_valid, result = validate_resource_file(file)
    if not is_valid:
        flash(result, 'danger')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))

    filename = result
    
    try:
        # Create resources directory if it doesn't exist
        resource_dir = os.path.join(SUBJECTS_DIR, subject_name, 'resources')
        os.makedirs(resource_dir, exist_ok=True)
        
        # Save the file
        filepath = os.path.join(resource_dir, filename)
        file.save(filepath)
        
        flash(f'Ressource "{filename}" téléchargée avec succès!', 'success')
    except Exception as e:
        flash(f'Erreur lors du téléchargement: {str(e)}', 'danger')
    
    return redirect(url_for('subject.view_resources', subject_name=subject_name))


@subject_bp.route('/<subject_name>/resources/<filename>/delete', methods=['POST'])
@login_required
def delete_resource(subject_name, filename):
    """Delete a resource file (teachers only, owner only)"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    if session.get('role') != 'teacher' or session.get('username') != subject.get('teacher'):
        flash('Seul le propriétaire peut supprimer des ressources.', 'danger')
        return redirect(url_for('subject.view_resources', subject_name=subject_name))
    
    try:
        # Secure the filename
        filename = secure_filename(filename)
        filepath = os.path.join(SUBJECTS_DIR, subject_name, 'resources', filename)
        
        # Verify file is in the correct directory
        if not os.path.abspath(filepath).startswith(os.path.abspath(os.path.join(SUBJECTS_DIR, subject_name, 'resources'))):
            flash('Chemin de fichier invalide.', 'danger')
            return redirect(url_for('subject.view_resources', subject_name=subject_name))
        
        if os.path.exists(filepath):
            os.remove(filepath)
            flash(f'Ressource "{filename}" supprimée avec succès!', 'success')
        else:
            flash('Ressource introuvable.', 'warning')
    except Exception as e:
        flash(f'Erreur lors de la suppression: {str(e)}', 'danger')
    
    return redirect(url_for('subject.view_resources', subject_name=subject_name))


@subject_bp.route('/<subject_name>/resources/<filename>/download')
@login_required
def download_resource(subject_name, filename):
    """Download a resource file"""
    subject = get_subject_by_name(subject_name)
    
    if not subject:
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.list_subjects'))
    
    try:
        # Secure the filename
        filename = secure_filename(filename)
        filepath = os.path.join(SUBJECTS_DIR, subject_name, 'resources', filename)
        
        # Verify file is in the correct directory (prevent directory traversal)
        if not os.path.abspath(filepath).startswith(os.path.abspath(os.path.join(SUBJECTS_DIR, subject_name, 'resources'))):
            flash('Chemin de fichier invalide.', 'danger')
            return redirect(url_for('subject.view_resources', subject_name=subject_name))
        
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            flash('Ressource introuvable.', 'warning')
    except Exception as e:
        flash(f'Erreur lors du téléchargement: {str(e)}', 'danger')
    
    return redirect(url_for('subject.view_resources', subject_name=subject_name))

