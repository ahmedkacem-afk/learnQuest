"""
QCM endpoints: create and take QCMs
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import os
from utils.decorators import login_required, teacher_required
from utils.helpers import (
    get_subjects, get_achievements, save_achievements,
    load_json, save_json, SUBJECTS_DIR, get_subject_by_name
)

qcm_bp = Blueprint('qcm', __name__, url_prefix='/subject/<subject_name>/qcm')


def _ensure_owner(subject_name):
    """Check current teacher owns the subject; return subject data or None."""
    subject = get_subject_by_name(subject_name)
    if not subject:
        return None
    if session.get('username') != subject.get('teacher'):
        return None
    return subject


@qcm_bp.route('/create', methods=['GET', 'POST'])
@teacher_required
def create_qcm(subject_name):
    """Create QCM page - handles both display and submission"""
    if subject_name not in get_subjects():
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('dashboard.teacher_dashboard'))

    # Only the subject owner can create/edit
    if session.get('role') != 'teacher' or _ensure_owner(subject_name) is None:
        flash('Seul le propriétaire peut créer des QCM pour cette matière.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    questions = session.get('qcm_questions', [])
    qcm_title = session.get('qcm_title', '')
    qcm_points = session.get('qcm_points', 10)
    
    if request.method == 'POST':
        action = request.form.get('action', 'add_question')
        title = request.form.get('title', '').strip()
        points = int(request.form.get('points', 10))
        
        # Store QCM metadata in session
        session['qcm_title'] = title
        session['qcm_points'] = points
        
        if not title:
            flash('Le titre du QCM est requis.', 'danger')
            return render_template('qcm_create.html', 
                                 subject_name=subject_name,
                                 questions=questions,
                                 qcm_title=qcm_title,
                                 qcm_points=qcm_points)
        
        if action == 'add_question':
            # Add a single question
            question_text = request.form.get('question_text', '').strip()
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            correct_answer = request.form.get('correct_answer', '').strip()
            
            # Check if all fields are filled
            if not question_text:
                flash('Le texte de la question est requis.', 'danger')
            elif not option_a:
                flash('L\'option A est requise.', 'danger')
            elif not option_b:
                flash('L\'option B est requise.', 'danger')
            elif not option_c:
                flash('L\'option C est requise.', 'danger')
            elif not correct_answer:
                flash('Vous devez sélectionner une réponse correcte.', 'danger')
            else:
                # All fields filled, add the question
                # Map answer letter to option text
                answer_map = {'a': option_a, 'b': option_b, 'c': option_c}
                new_question = {
                    'question': question_text,
                    'options': [option_a, option_b, option_c],
                    'answer': answer_map[correct_answer]
                }
                questions.append(new_question)
                session['qcm_questions'] = questions
                flash(f'Question {len(questions)} ajoutée avec succès!', 'success')
            
            return render_template('qcm_create.html',
                                 subject_name=subject_name,
                                 questions=questions,
                                 qcm_title=title,
                                 qcm_points=points)
        
        elif action == 'finish':
            # Finish and save QCM
            if not questions:
                flash('Veuillez ajouter au moins une question.', 'warning')
                return render_template('qcm_create.html',
                                     subject_name=subject_name,
                                     questions=questions,
                                     qcm_title=title,
                                     qcm_points=points)
            
            # Save QCM to JSON file
            qcm_data = {
                'title': title,
                'questions': questions,
                'points': points
            }
            
            qcm_dir = os.path.join(SUBJECTS_DIR, subject_name, 'qcms')
            os.makedirs(qcm_dir, exist_ok=True)
            filename = f"{title.lower().replace(' ', '_')}.json"
            qcm_path = os.path.join(qcm_dir, filename)
            save_json(qcm_path, qcm_data)
            
            # Clear session
            session.pop('qcm_questions', None)
            session.pop('qcm_title', None)
            session.pop('qcm_points', None)
            
            flash(f'QCM "{title}" créé avec succès avec {len(questions)} questions!', 'success')
            return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    # GET request
    return render_template('qcm_create.html',
                         subject_name=subject_name,
                         questions=questions,
                         qcm_title=qcm_title,
                         qcm_points=qcm_points)


@qcm_bp.route('/<qcm_filename>/take', methods=['GET', 'POST'])
@login_required
def take_qcm(subject_name, qcm_filename):
    """Take QCM page - handles both display and submission"""
    # Only students can take QCMs
    if session.get('role') != 'student':
        flash('Seuls les étudiants peuvent répondre aux QCM.', 'danger')
        return redirect(url_for('dashboard.teacher_dashboard'))
    
    if subject_name not in get_subjects():
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    qcm_path = os.path.join(SUBJECTS_DIR, subject_name, 'qcms', qcm_filename)
    if not os.path.exists(qcm_path):
        flash('QCM introuvable.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    qcm_data = load_json(qcm_path)
    
    if request.method == 'POST':
        # Grade the QCM
        score = 0
        total_questions = len(qcm_data['questions'])
        qcm_key = f"{subject_name}/{qcm_filename}"
        
        for i, question in enumerate(qcm_data['questions']):
            user_answer = request.form.get(f'question_{i}')
            if user_answer == question['answer']:
                score += 1
        
        # Update achievements only once per QCM
        points_earned = 0
        if session.get('role') == 'student':
            username = session.get('username')
            achievements = get_achievements()
            
            if username not in achievements:
                achievements[username] = {'points': 0, 'badges': [], 'completed_qcms': []}
            user_record = achievements[username]
            if 'completed_qcms' not in user_record:
                user_record['completed_qcms'] = []

            if qcm_key in user_record['completed_qcms']:
                flash('Vous avez déjà complété ce QCM. Les points ne sont attribués qu\'une seule fois.', 'info')
                return redirect(url_for('subject.view_subject', subject_name=subject_name))
            
            points_earned = int((score / total_questions) * qcm_data.get('points', 10))
            user_record['points'] += points_earned
            user_record['completed_qcms'].append(qcm_key)
            
            # Award badges based on performance
            if score == total_questions and 'Perfect Score' not in user_record['badges']:
                user_record['badges'].append('Perfect Score')
            
            save_achievements(achievements)
        
        flash(f'QCM terminé! Score: {score}/{total_questions} ({points_earned} points gagnés)', 'success')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))
    
    # GET request
    return render_template('qcm_take.html',
                         subject_name=subject_name,
                         qcm=qcm_data,
                         qcm_filename=qcm_filename)


@qcm_bp.route('/<qcm_filename>/delete', methods=['POST'])
@teacher_required
def delete_qcm(subject_name, qcm_filename):
    """Delete a QCM file (subject owner only)."""
    # Verify subject exists and ownership
    if subject_name not in get_subjects():
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('dashboard.teacher_dashboard'))
    if _ensure_owner(subject_name) is None:
        flash('Seul le propriétaire peut supprimer ce QCM.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))

    qcm_path = os.path.join(SUBJECTS_DIR, subject_name, 'qcms', qcm_filename)
    if not os.path.exists(qcm_path):
        flash('QCM introuvable.', 'warning')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))

    try:
        os.remove(qcm_path)
        flash('QCM supprimé avec succès.', 'success')
    except Exception as exc:
        flash(f'Erreur lors de la suppression du QCM: {exc}', 'danger')

    return redirect(url_for('subject.view_subject', subject_name=subject_name))


@qcm_bp.route('/<qcm_filename>/edit', methods=['GET', 'POST'])
@teacher_required
def edit_qcm(subject_name, qcm_filename):
    """Edit an existing QCM (subject owner only)."""
    if subject_name not in get_subjects():
        flash('Matière introuvable.', 'danger')
        return redirect(url_for('dashboard.teacher_dashboard'))
    if _ensure_owner(subject_name) is None:
        flash('Seul le propriétaire peut éditer ce QCM.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))

    qcm_path = os.path.join(SUBJECTS_DIR, subject_name, 'qcms', qcm_filename)
    if not os.path.exists(qcm_path):
        flash('QCM introuvable.', 'danger')
        return redirect(url_for('subject.view_subject', subject_name=subject_name))

    # Use dedicated session keys to avoid clashing with creation flow
    questions = session.get('qcm_edit_questions', [])
    qcm_title = session.get('qcm_edit_title', '')
    qcm_points = session.get('qcm_edit_points', 10)

    # First GET load
    if request.method == 'GET' or not questions:
        data = load_json(qcm_path)
        questions = data.get('questions', [])
        qcm_title = data.get('title', '')
        qcm_points = data.get('points', 10)
        session['qcm_edit_questions'] = questions
        session['qcm_edit_title'] = qcm_title
        session['qcm_edit_points'] = qcm_points

    if request.method == 'POST':
        action = request.form.get('action', 'add_question')
        title = request.form.get('title', '').strip()
        points = int(request.form.get('points', 10))

        # Persist metadata in session during editing
        session['qcm_edit_title'] = title
        session['qcm_edit_points'] = points

        if not title:
            flash('Le titre du QCM est requis.', 'danger')
            return render_template('qcm_create.html',
                                 subject_name=subject_name,
                                 questions=questions,
                                 qcm_title=qcm_title,
                                 qcm_points=qcm_points)

        if action == 'add_question':
            question_text = request.form.get('question_text', '').strip()
            option_a = request.form.get('option_a', '').strip()
            option_b = request.form.get('option_b', '').strip()
            option_c = request.form.get('option_c', '').strip()
            correct_answer = request.form.get('correct_answer', '').strip()

            if not question_text:
                flash('Le texte de la question est requis.', 'danger')
            elif not option_a:
                flash('L\'option A est requise.', 'danger')
            elif not option_b:
                flash('L\'option B est requise.', 'danger')
            elif not option_c:
                flash('L\'option C est requise.', 'danger')
            elif not correct_answer:
                flash('Vous devez sélectionner une réponse correcte.', 'danger')
            else:
                answer_map = {'a': option_a, 'b': option_b, 'c': option_c}
                new_question = {
                    'question': question_text,
                    'options': [option_a, option_b, option_c],
                    'answer': answer_map[correct_answer]
                }
                questions.append(new_question)
                session['qcm_edit_questions'] = questions
                flash(f'Question {len(questions)} ajoutée avec succès!', 'success')

            return render_template('qcm_create.html',
                                 subject_name=subject_name,
                                 questions=questions,
                                 qcm_title=title,
                                 qcm_points=points)

        if action == 'finish':
            if not questions:
                flash('Veuillez ajouter au moins une question.', 'warning')
                return render_template('qcm_create.html',
                                     subject_name=subject_name,
                                     questions=questions,
                                     qcm_title=title,
                                     qcm_points=points)

            qcm_data = {
                'title': title,
                'questions': questions,
                'points': points
            }

            # Overwrite existing file
            save_json(qcm_path, qcm_data)

            # Clear edit session data
            session.pop('qcm_edit_questions', None)
            session.pop('qcm_edit_title', None)
            session.pop('qcm_edit_points', None)

            flash(f'QCM "{title}" mis à jour avec succès!', 'success')
            return redirect(url_for('subject.view_subject', subject_name=subject_name))

    # GET or fall-through render
    return render_template('qcm_create.html',
                         subject_name=subject_name,
                         questions=questions,
                         qcm_title=qcm_title,
                         qcm_points=qcm_points)
