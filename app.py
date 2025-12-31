from flask import Flask, render_template, request, redirect, Response, url_for
import json

app = Flask(__name__)

def load_data():
    with open('data/content.json', 'r') as f:
        return json.load(f)

def save_data(data):
    with open('data/content.json', 'w') as f:
        json.dump(data, f, indent=4)

def check_auth(username, password):
    return username == 'rushik' and password == '123ryushioh'

def authenticate():
    return Response(
        'Authentication Required', 401,
        {'WWW-Authenticate': 'Basic realm="Login Required"'}
    )

def requires_auth(f):
    def decorated(*args, **kwargs):
        from flask import request
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    decorated.__name__ = f.__name__
    return decorated

@app.route('/')
def index():
    data = load_data()
    return render_template('index.html', data=data)

@app.route('/about')
def about():
    data = load_data()
    return render_template('about.html', data=data)

@app.route('/projects')
def projects():
    data = load_data()
    return render_template('projects.html', data=data)

@app.route('/contact')
def contact():
    data = load_data()
    return render_template('contact.html', data=data)

@app.route('/admin', methods=['GET', 'POST'])
@requires_auth
def admin():
    data = load_data()
    if request.method == 'POST':
        # Update skills
        skills_raw = request.form.get('skills', '')
        data['skills'] = [skill.strip() for skill in skills_raw.split(',') if skill.strip()]
        
        # Update projects - get all projects data from the form
        projects = []
        titles = request.form.getlist('title')
        descriptions = request.form.getlist('description')
        links = request.form.getlist('link')
        
        for t, d, l in zip(titles, descriptions, links):
            if t.strip():  # skip empty titles
                projects.append({
                    "title": t.strip(),
                    "description": d.strip(),
                    "link": l.strip()
                })
        data['projects'] = projects
        
        save_data(data)
        return redirect(url_for('admin'))
    
    skills_str = ', '.join(data.get('skills', []))
    projects = data.get('projects', [])
    return render_template('admin.html', skills=skills_str, projects=projects)

@app.route('/resume')
def resume():
    data = load_data()
    return render_template('resume.html', data=data)

@app.route('/admin/resume', methods=['GET', 'POST'])
@requires_auth
def admin_resume():
    data = load_data()
    if request.method == 'POST':
        # Update introduction and study fields
        data['about'] = request.form.get('about', data.get('about', ''))
        data['education'] = request.form.get('education', data.get('education', ''))
        data['certificates'] = request.form.getlist('certificates')  # ✅ collect all inputs
        save_data(data)
        return redirect(url_for('admin_resume'))

    # ✅ Pass certificates as a list for the form to display correctly
    data['certificates_list'] = data.get('certificates', [])
    return render_template('admin_resume.html', data=data)

@app.route('/achievements')
def achievements():
    data = load_data()
    achievements = data.get('achievements', [])
    return render_template('achievements.html', achievements=achievements)

@app.route('/admin/achievements', methods=['GET', 'POST'])
@requires_auth
def admin_achievements():
    data = load_data()
    achievements = data.get('achievements', [])

    if request.method == 'POST':
        action = request.form.get('action')
        ach_id = request.form.get('id')
        print("Received action:", action)
        print("Achievement ID:", ach_id)

        if action == 'add':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            if title and description:
                new_id = max([a['id'] for a in achievements], default=0) + 1
                achievements.append({
                    'id': new_id,
                    'title': title,
                    'description': description
                })
                data['achievements'] = achievements
                save_data(data)

        elif action == 'edit' and ach_id:
            ach_id = int(ach_id)
            for a in achievements:
                if a['id'] == ach_id:
                    a['title'] = request.form.get('title', '').strip()
                    a['description'] = request.form.get('description', '').strip()
                    break
            data['achievements'] = achievements
            save_data(data)

        elif action == 'delete' and ach_id:
            ach_id = int(ach_id)
            print("Attempting to delete ID:", ach_id)
            achievements = [a for a in achievements if a['id'] != ach_id]
            data['achievements'] = achievements
            save_data(data)

        return redirect(url_for('admin_achievements'))

    return render_template('admin_achievements.html', achievements=achievements)

if __name__ == '__main__':
    app.run(debug=True)
