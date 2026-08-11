from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="test123",
        database="site_access"
    )

# Home Page - Show "in" table
@app.route('/')
def home():
    search_query = request.args.get('search', '')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    #cursor.execute("SELECT * FROM site_in")
    
    if search_query:
        cursor.execute("SELECT * FROM site_in WHERE site_id LIKE %s", ('%' + search_query + '%',))
    else:
        cursor.execute("SELECT * FROM site_in")
    
    entries = cursor.fetchall()
    conn.close()
    return render_template('home.html', entries=entries)

# Add Entry
@app.route('/add_entry', methods=['POST'])
def add_entry():
    site_id = request.form['site_id'].upper()
    name = request.form['name']
    contact_number = request.form['contact_number']
    in_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO site_in (site_id, name, contact_number, in_time) VALUES (%s, %s, %s, %s)", 
                   (site_id, name, contact_number, in_time))
    conn.commit()
    conn.close()
    
    return redirect(url_for('home'))

# Move to in_out (Out button)
@app.route('/move_out/<site_id>')
def move_out(site_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Get the record
    cursor.execute("SELECT * FROM site_in WHERE site_id = %s", (site_id,))
    entry = cursor.fetchone()

    if entry:
        out_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("INSERT INTO site_in_out (site_id, name, contact_number, in_time, out_time) VALUES (%s, %s, %s, %s, %s)", 
                       (entry['site_id'], entry['name'], entry['contact_number'], entry['in_time'], out_time))
        cursor.execute("DELETE FROM site_in WHERE site_id = %s", (site_id,))
        conn.commit()

    conn.close()
    return redirect(url_for('home'))

# Edit Entry
@app.route('/edit_entry/<site_id>', methods=['GET', 'POST'])
def edit_entry(site_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        name = request.form['name']
        contact_number = request.form['contact_number']
        cursor.execute("UPDATE site_in SET name=%s, contact_number=%s WHERE site_id=%s", 
                       (name, contact_number, site_id))
        conn.commit()
        conn.close()
        return redirect(url_for('home'))

    cursor.execute("SELECT * FROM site_in WHERE site_id = %s", (site_id,))
    entry = cursor.fetchone()
    conn.close()
    return render_template('edit.html', entry=entry)


@app.route('/delete_entry/<site_id>')
def delete_entry(site_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Delete the entry from the database
    cursor.execute("DELETE FROM site_in WHERE site_id = %s", (site_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('home'))


@app.route('/log')
def log():
    search_query = request.args.get('search', '')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    if search_query:
        cursor.execute("SELECT * FROM site_in_out WHERE site_id LIKE %s", ('%' + search_query + '%',))
    else:
        cursor.execute("SELECT * FROM site_in_out")
    
    
    entries = cursor.fetchall()
    conn.close()
    return render_template('log.html', entries=entries)



if __name__ == '__main__':
    app.run(debug=True)
