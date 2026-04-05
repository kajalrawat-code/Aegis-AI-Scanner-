from fpdf import FPDF
from flask import make_response
from scanner import run_scan
from flask import Flask, render_template, redirect, url_for, request, flash
from models import db, User, ScanResult
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)


app.config['SECRET_KEY'] = 'aegis_ai_secret_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login' 
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()

@app.route('/')
@login_required
def index():
    
    return render_template('index.html', name=current_user.username)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(username=username).first()
        if user_exists:
            flash('Username already exists!')
            return redirect(url_for('signup'))
        
        # Naya user create karna
        new_user = User(username=username, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created successfully! Please login.')
       
        return redirect(url_for('login')) 
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
        
            return redirect(url_for('index')) 
        else:
            flash('Login fail! Username ya Password galat hai.')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Aap logout ho chuke hain.')
    return redirect(url_for('login'))


@app.route('/scan', methods=['POST'])
@login_required
def scan():
    target = request.form.get('url')
    
    # Scanner call ho raha hai
    vulnerabilities = run_scan(target) 

    # Database mein save ho raha hai
    new_scan = ScanResult(target_url=target, vulnerabilities_found=vulnerabilities, user_id=current_user.id)
    db.session.add(new_scan)
    db.session.commit()

    # Sabse zaroori line: Yahan saare variables pass hone chahiye
    return render_template('index.html', 
                           result=vulnerabilities, 
                           target=target, 
                           scan_id=new_scan.id, 
                           name=current_user.username)

    vulnerabilities = run_scan(target)


@app.route('/download_pdf/<int:scan_id>')
@login_required
def download_pdf(scan_id):
  
    scan = ScanResult.query.get_or_404(scan_id)
    
   
    pdf = FPDF()
    pdf.add_page()
    
    # Header Section
    pdf.set_fill_color(26, 42, 108) # Dark Blue color
    pdf.rect(0, 0, 210, 40, 'F')
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", 'B', 24)
    pdf.cell(0, 20, "AEGIS-AI SCAN REPORT", ln=True, align='C')
    
   
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(50, 10, "Target Website:", 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, scan.target_url, 1)
    
    pdf.ln(15)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(50, 10, "Date of Scan:", 0)
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, scan.timestamp.strftime('%d-%m-%Y %H:%M'), 1)
    
    pdf.ln(20)
    pdf.set_font("Arial", 'B', 14)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(0, 10, "Vulnerability Findings:", ln=True, fill=True)
    
    pdf.ln(5)
    pdf.set_font("Arial", '', 11)

    pdf.multi_cell(0, 10, scan.vulnerabilities_found, border=1)
    
  
    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers['Content-Type'] = 'application/pdf'
    # Purani line:

    response.headers['Content-Disposition'] = f'inline; filename=Aegis_Report_{scan_id}.pdf'
    
    return response

@app.route('/history')
@login_required
def history():
    # 'order_status' ko badal kar 'order_by' kar dijiye
    user_scans = ScanResult.query.filter_by(user_id=current_user.id).order_by(ScanResult.timestamp.desc()).all()
    
    return render_template('history.html', scans=user_scans, name=current_user.username)

if __name__ == '__main__':
    app.run(debug=True)