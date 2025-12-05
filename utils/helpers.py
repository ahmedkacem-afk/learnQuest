"""
Helper functions for data management
"""
import json
import os
import shutil

# File paths
USERS_FILE = 'users.json'
ACHIEVEMENTS_FILE = 'achievements.json'
ANNOUNCEMENTS_FILE = 'announcements.json'
SUBJECTS_FILE = 'subjects.json'
SUBJECTS_DIR = 'subjects'


def load_json(filename):
    """Load JSON data from file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_json(filename, data):
    """Save JSON data to file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_users():
    """Get all users from users.json"""
    data = load_json(USERS_FILE)
    # Handle nested array structure in the JSON file
    if 'users' in data:
        users_list = data['users']
        if isinstance(users_list, list) and len(users_list) > 0:
            if isinstance(users_list[0], list):
                return users_list[0]
            return users_list
    return []


def save_users(users):
    """Save users to users.json"""
    save_json(USERS_FILE, {'users': [users]})


def get_achievements():
    """Get achievements data"""
    data = load_json(ACHIEVEMENTS_FILE)
    if 'achievements' in data and isinstance(data['achievements'], list) and len(data['achievements']) > 0:
        return data['achievements'][0]
    return {}


def save_achievements(achievements):
    """Save achievements data"""
    save_json(ACHIEVEMENTS_FILE, {'achievements': [achievements]})


def get_announcements():
    """Get announcements data"""
    data = load_json(ANNOUNCEMENTS_FILE)
    return data.get('announcements', [])


def save_announcements(announcements):
    """Save announcements data"""
    save_json(ANNOUNCEMENTS_FILE, {'announcements': announcements})


def get_subjects():
    """Get list of available subjects"""
    subjects = []
    if os.path.exists(SUBJECTS_DIR):
        for subject_name in os.listdir(SUBJECTS_DIR):
            subject_path = os.path.join(SUBJECTS_DIR, subject_name)
            if os.path.isdir(subject_path):
                subjects.append(subject_name)
    return subjects


def get_subject_qcms(subject_name):
    """Get all QCMs for a subject"""
    qcms = []
    qcm_dir = os.path.join(SUBJECTS_DIR, subject_name, 'qcms')
    if os.path.exists(qcm_dir):
        for filename in os.listdir(qcm_dir):
            if filename.endswith('.json'):
                qcm_path = os.path.join(qcm_dir, filename)
                qcm_data = load_json(qcm_path)
                qcm_data['filename'] = filename
                qcms.append(qcm_data)
    return qcms


def get_subject_resources(subject_name):
    """Get all resources for a subject"""
    resources = []
    resource_dir = os.path.join(SUBJECTS_DIR, subject_name, 'resources')
    if os.path.exists(resource_dir):
        for filename in os.listdir(resource_dir):
            resource_path = os.path.join(resource_dir, filename)
            if os.path.isfile(resource_path):
                resources.append(filename)
    return resources


def get_subjects_data():
    """Get subjects metadata from subjects.json"""
    data = load_json(SUBJECTS_FILE)
    return data.get('subjects', [])


def save_subjects_data(subjects):
    """Save subjects metadata to subjects.json"""
    save_json(SUBJECTS_FILE, {'subjects': subjects})


def get_subject_by_name(subject_name):
    """Get subject data by name"""
    subjects = get_subjects_data()
    for subject in subjects:
        if subject['name'] == subject_name:
            return subject
    return None


def add_subject(name, description, teacher):
    """Add a new subject"""
    subjects = get_subjects_data()
    new_id = max([s.get('id', 0) for s in subjects], default=0) + 1
    
    from datetime import datetime
    new_subject = {
        'id': new_id,
        'name': name,
        'description': description,
        'teacher': teacher,
        'created_at': datetime.now().strftime('%Y-%m-%d')
    }
    
    subjects.append(new_subject)
    save_subjects_data(subjects)
    
    # Create subject directory structure
    subject_path = os.path.join(SUBJECTS_DIR, name)
    os.makedirs(os.path.join(subject_path, 'qcms'), exist_ok=True)
    os.makedirs(os.path.join(subject_path, 'resources'), exist_ok=True)
    
    return new_subject


def delete_subject(subject_name):
    """Delete a subject and its folder"""
    # Remove from subjects.json
    subjects = get_subjects_data()
    subjects = [s for s in subjects if s['name'] != subject_name]
    save_subjects_data(subjects)
    
    # Delete the subject folder and all its contents
    subject_path = os.path.join(SUBJECTS_DIR, subject_name)
    if os.path.exists(subject_path):
        shutil.rmtree(subject_path)


def update_subject(subject_name, description):
    """Update subject description"""
    subjects = get_subjects_data()
    for subject in subjects:
        if subject['name'] == subject_name:
            subject['description'] = description
    save_subjects_data(subjects)
