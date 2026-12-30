# P2P Learning Platform

## Setup (one time)
1. Install Python 3 and MySQL Server, and make sure MySQL is running.
2. Create the database: open `schema.sql` in MySQL Workbench and run it
   (or in Command Prompt / Terminal: `mysql -u root -p < schema.sql`).
3. Install the Python packages: `pip install -r requirements.txt`
4. Set your MySQL password in the terminal (never type it into the code):
   Command Prompt: `set DB_PASSWORD=YourPasswordHere`
   PowerShell: `$env:DB_PASSWORD="YourPasswordHere"`

## Run
    python app.py

Then open http://localhost:5000 (do not double-click the HTML files, the forms need the server).

## See the saved data
    USE p2p_learning;
    SELECT id, name, email, created_at FROM users;
    SELECT * FROM enrollments;
    SELECT * FROM mentors;
    SELECT * FROM messages;

This setup is for running on your own computer. Before putting it online, use a
production server, HTTPS, a fixed SECRET_KEY, a MySQL user other than root,
and add CSRF protection and login rate limits.
