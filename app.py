from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from flask_session import Session
from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
from dotenv import load_dotenv
import qrcode
from io import BytesIO

load_dotenv()

app = Flask(__name__)

SESSION_SECRET = os.getenv('SESSION_SECRET')
if not SESSION_SECRET:
    raise ValueError("SESSION_SECRET environment variable is not set")
app.config['SECRET_KEY'] = SESSION_SECRET
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set")
engine = create_engine(DATABASE_URL)

ADMIN_USERNAME = os.getenv('ADMIN_USERNAME')
ADMIN_PASSWORD_PLAIN = os.getenv('ADMIN_PASSWORD')
if not ADMIN_USERNAME or not ADMIN_PASSWORD_PLAIN:
    raise ValueError("ADMIN_USERNAME and ADMIN_PASSWORD environment variables must be set")

ADMIN_PASSWORD_HASH = generate_password_hash(ADMIN_PASSWORD_PLAIN)

def init_db():
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS tickets (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                serial_number TEXT UNIQUE NOT NULL,
                buyer_name TEXT NOT NULL,
                contact_number TEXT NOT NULL,
                ticket_type TEXT NOT NULL,
                payment_status TEXT NOT NULL,
                purchase_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                checked_in BOOLEAN DEFAULT FALSE
            )
        """))
        conn.commit()

init_db()

@app.route('/')
def index():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session['logged_in'] = True
            session['username'] = username
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    ticket = None
    error = None
    
    if request.method == 'POST':
        serial_number = request.form.get('serial_number')
        
        with engine.connect() as conn:
            result = conn.execute(
                text("SELECT * FROM tickets WHERE serial_number = :serial"),
                {'serial': serial_number}
            )
            ticket = result.fetchone()
            
            if not ticket:
                error = "❌ Invalid Ticket Serial Number"
    
    return render_template('dashboard.html', ticket=ticket, error=error)

@app.route('/mark-used/<serial_number>', methods=['POST'])
def mark_used(serial_number):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    with engine.connect() as conn:
        conn.execute(
            text("UPDATE tickets SET checked_in = TRUE WHERE serial_number = :serial"),
            {'serial': serial_number}
        )
        conn.commit()
    
    flash('Ticket marked as checked in!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/all-tickets')
def all_tickets():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM tickets ORDER BY purchase_date DESC"))
        tickets = result.fetchall()
    
    return render_template('all_tickets.html', tickets=tickets)

@app.route('/add-ticket', methods=['POST'])
def add_ticket():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    serial_number = request.form.get('serial_number')
    buyer_name = request.form.get('buyer_name')
    contact_number = request.form.get('contact_number')
    ticket_type = request.form.get('ticket_type')
    payment_status = request.form.get('payment_status')
    
    try:
        with engine.connect() as conn:
            conn.execute(
                text("""
                    INSERT INTO tickets (serial_number, buyer_name, contact_number, ticket_type, payment_status)
                    VALUES (:serial, :name, :contact, :type, :payment)
                """),
                {
                    'serial': serial_number,
                    'name': buyer_name,
                    'contact': contact_number,
                    'type': ticket_type,
                    'payment': payment_status
                }
            )
            conn.commit()
        flash('Ticket added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding ticket: {str(e)}', 'danger')
    
    return redirect(url_for('all_tickets'))

@app.route('/edit-ticket/<ticket_id>', methods=['POST'])
def edit_ticket(ticket_id):
    if 'logged_in' not in session:
        print(f"Edit ticket denied - not logged in for ticket_id: {ticket_id}")
        return redirect(url_for('login'))
    
    buyer_name = request.form.get('buyer_name')
    contact_number = request.form.get('contact_number')
    ticket_type = request.form.get('ticket_type')
    payment_status = request.form.get('payment_status')
    
    print(f"Editing ticket {ticket_id}:")
    print(f"  Buyer Name: {buyer_name}")
    print(f"  Contact: {contact_number}")
    print(f"  Type: {ticket_type}")
    print(f"  Payment: {payment_status}")
    
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("""
                    UPDATE tickets 
                    SET buyer_name = :name, contact_number = :contact, 
                        ticket_type = :type, payment_status = :payment
                    WHERE id = :id
                """),
                {
                    'name': buyer_name,
                    'contact': contact_number,
                    'type': ticket_type,
                    'payment': payment_status,
                    'id': ticket_id
                }
            )
            conn.commit()
            print(f"Ticket {ticket_id} updated successfully. Rows affected: {result.rowcount}")
        flash('Ticket updated successfully!', 'success')
    except Exception as e:
        print(f"Error updating ticket {ticket_id}: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f'Error updating ticket: {str(e)}', 'danger')
    
    return redirect(url_for('all_tickets'))

@app.route('/delete-ticket/<ticket_id>', methods=['POST'])
def delete_ticket(ticket_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    try:
        with engine.connect() as conn:
            conn.execute(
                text("DELETE FROM tickets WHERE id = :id"),
                {'id': ticket_id}
            )
            conn.commit()
        flash('Ticket deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting ticket: {str(e)}', 'danger')
    
    return redirect(url_for('all_tickets'))

@app.route('/qrcode/<serial_number>')
def generate_qrcode(serial_number):
    if 'logged_in' not in session:
        print(f"QR code access denied - not logged in for serial: {serial_number}")
        return redirect(url_for('login'))
    
    try:
        print(f"Generating QR code for serial: {serial_number}")
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(serial_number)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        
        download = request.args.get('download', 'false').lower() == 'true'
        print(f"QR code generated successfully. Download mode: {download}")
        
        response = send_file(
            buf, 
            mimetype='image/png',
            as_attachment=download,
            download_name=f'ticket_{serial_number}.png' if download else None
        )
        
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        
        return response
    except Exception as e:
        print(f"QR Code generation error for {serial_number}: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f'Error generating QR code: {str(e)}', 'danger')
        return redirect(url_for('all_tickets'))

@app.route('/scanner')
def scanner():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    return render_template('scanner.html')

if __name__ == '__main__':
    app.config['DEBUG'] = False
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False)
