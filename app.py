from flask import Flask, request, jsonify, render_template, send_file, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import json
import logging
from fuzzywuzzy import fuzz
import os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'insaaf-ai-secret-key-2025'
logging.basicConfig(level=logging.DEBUG)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, username):
        self.id = username

# Load user for Flask-Login
@login_manager.user_loader
def load_user(username):
    users = load_users()
    if username in users:
        return User(username)
    return None

# Load users from users.json
def load_users():
    try:
        with open('users.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

# Save users to users.json
def save_users(users):
    with open('users.json', 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)

# Load JSON dataset
try:
    with open('data/dataset.json', 'r', encoding='utf-8') as f:
        dataset = json.load(f)
    app.logger.info(f"Loaded {len(dataset)} entries from dataset.json")
except Exception as e:
    app.logger.error(f"Error loading dataset: {e}")
    dataset = []

def get_answer(query, lang='en'):
    query = query.lower().strip()
    best_match = None
    best_score = 0
    for item in dataset:
        if f'question_{lang}' in item:
            question = item[f'question_{lang}'].lower().strip()
            score = fuzz.partial_ratio(query, question)
            if score > best_score and score > 80:
                best_score = score
                best_match = item[f'answer_{lang}']
    return best_match or f"Sorry, I don't understand your question. Try asking something like 'What is talaq?'{' (طلاق کیا ہے؟)' if lang == 'ur' else ''}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('chatbot'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        users = load_users()
        if username in users and check_password_hash(users[username]['password'], password):
            user = User(username)
            login_user(user)
            return redirect(url_for('chatbot'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('chatbot'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        users = load_users()
        if username in users:
            flash('Username already exists')
        else:
            users[username] = {'password': generate_password_hash(password)}
            save_users(users)
            flash('Registration successful! Please log in.')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/chatbot')
@login_required
def chatbot():
    templates = [item for item in dataset if item.get('type') == 'document_template']
    return render_template('chatbot.html', response='', templates=templates, selected_lang='en')

@app.route('/chat', methods=['POST'])
@login_required
def chat():
    if request.is_json:
        data = request.get_json()
        query = data.get('query', '')
        lang = data.get('lang', 'en')
    else:
        query = request.form.get('query', '')
        lang = request.form.get('lang', 'en')
    response = get_answer(query, lang)
    if request.is_json:
        return jsonify({'response': response})
    templates = [item for item in dataset if item.get('type') == 'document_template']
    return render_template('chatbot.html', response=response, templates=templates, selected_lang=lang)

@app.route('/download', methods=['POST'])
@login_required
def download():
    template_id = int(request.form.get('template_id'))
    for item in dataset:
        if item['id'] == template_id and item.get('type') == 'document_template':
            file_path = item['template_path']
            if os.path.exists(file_path):
                return send_file(file_path, as_attachment=True, download_name=f"{item['document_type'].lower().replace(' ', '_')}.pdf")
            else:
                app.logger.error(f"File not found: {file_path}")
                templates = [item for item in dataset if item.get('type') == 'document_template']
                return render_template('chatbot.html', response=f"Error: {file_path} not found", templates=templates, selected_lang='en')
    templates = [item for item in dataset if item.get('type') == 'document_template']
    return render_template('chatbot.html', response="Error: Invalid template selected", templates=templates, selected_lang='en')

@app.route('/preview', methods=['POST'])
@login_required
def preview():
    template_id = int(request.form.get('template_id'))
    for item in dataset:
        if item['id'] == template_id and item.get('type') == 'document_template':
            file_path = item['template_path']
            if os.path.exists(file_path):
                return send_file(file_path, as_attachment=False, mimetype='application/pdf')
            else:
                app.logger.error(f"File not found: {file_path}")
                templates = [item for item in dataset if item.get('type') == 'document_template']
                return render_template('chatbot.html', response=f"Error: {file_path} not found", templates=templates, selected_lang='en')
    templates = [item for item in dataset if item.get('type') == 'document_template']
    return render_template('chatbot.html', response="Error: Invalid template selected", templates=templates, selected_lang='en')

if __name__ == '__main__':
    app.run(debug=True, port=5000)