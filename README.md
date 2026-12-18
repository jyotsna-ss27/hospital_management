# CarePoint Hospital Management

A beginner-friendly Django application for managing hospital departments, doctors, schedules, patients, and appointments. Django handles the web application and authentication; MySQL stores the records.

## Requirements

- Python 3.10 or later
- MySQL Server running on `localhost:3306`
- MySQL database named `hospital_management`

## Setup on Windows

1. Open PowerShell in this project folder and create/activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install the project packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Set `MYSQL_PASSWORD` to the MySQL root password in your local `.env` file. The password is not part of the application source. You may also set `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_DATABASE` there if needed.

4. Create the database (for example, in MySQL Workbench or a MySQL client):

   ```sql
   CREATE DATABASE hospital_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

5. Apply migrations and create a staff login:

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. Start the development server and open http://127.0.0.1:8000/:

   ```powershell
   python manage.py runserver
   ```

The dashboard and all management pages require login. The staff login created above is used on the CarePoint sign-in page. The Django admin site is available at `/admin/`.

## Modules and safeguards

- Create, search, update, and delete departments, doctors, schedules, patients, and appointments.
- Appointment booking validates future date/time, active schedule, weekday and schedule hours, matching doctor, and duplicate doctor time slots. A doctor/time slot can only be used once; remove an appointment to make its slot available again.
- Department records in use by doctors and patient/doctor/schedule records used by appointments are protected from deletion.
- All POST forms include CSRF protection; successful and rejected operations display feedback.
- Admin pages are registered for all five record types.

## Fictional sample records

After running migrations on a fresh database, you can optionally execute `hospital_management.sql` using a MySQL client to load fictional sample departments, doctors, schedules, patients, and upcoming appointments. It assumes the tables are empty.
