# Privacy Settings Page (ShieldPriv) - Django Project

A Django-based privacy control application built as a school team project. It features a premium, dark-themed, glassmorphic UI, event-driven profile creation using Django signals, robust backend database validation, and client-side unsaved changes tracking.

---

## 🚀 Presentation Defense Cheat Sheet

This section outlines exactly what you and your teammate should say during your presentation.

### 1. The Core Architecture
* **Django's MVT Pattern**: Explain that the project uses Django's **Model-View-Template** pattern:
  - **Model (`PrivacySettings`)**: Manages the database schema and integrity.
  - **View (`privacy_settings_view`)**: Processes HTTP GET (displaying settings) and POST (updating/resetting values) requests with validation.
  - **Template (`privacy_settings.html`)**: Renders the responsive user interface, styled using custom vanilla CSS, with interactivity driven by vanilla JavaScript.

### 2. Key Technical Talking Points

#### Q1: Why did you link `PrivacySettings` using a `OneToOneField` to Django's built-in `User` model?
> **Answer**: It keeps the database clean and modular. The default `User` table is reserved purely for credentials and authentication. Our custom `PrivacySettings` table extends user profiles cleanly. Additionally, `on_delete=models.CASCADE` ensures that if a User is deleted, their settings are automatically cleaned up, preserving database integrity.

#### Q2: What is the purpose of the Django Signal (`post_save`)?
> **Answer**: Django Signals implement the **Observer Pattern**. It listens for a new registration in the `User` table and automatically instantiates a default `PrivacySettings` profile. This decouples user registration from the settings logic, ensuring that no user is ever created without a settings profile. We check `created=True` to guarantee profiles are only built on initial sign-up, not on profile updates.

#### Q3: How does the "Unsaved Changes" indicator work?
> **Answer**: When the settings page loads, vanilla JavaScript captures a snapshot of all toggle and dropdown values. The script attaches `change`/`input` listeners to each field. If any field differs from the initial snapshot, JS slides up the warning banner. If the user reverts the fields back to their original states, the banner slides down.

#### Q4: How is data validation handled?
> **Answer**: We use **defense-in-depth**. While the dropdown selects limit user choices on the page, a malicious user could intercept the request and POST arbitrary values. Our Django view validates that choice fields belong to the allowed lists (`MESSAGE_CHOICES` and `RETENTION_CHOICES`), returning an HTTP 400 Bad Request if validation fails.

---

## 🛠️ Setup & Local Running Instructions

Follow these instructions to run the project locally:

### 1. Prerequisites
Ensure you have Python installed.

### 2. Environment Setup
Clone/download the repository, open your terminal inside the folder, and run:

```bash
# Create a virtual environment
python -m venv .venv

# Activate the virtual environment
# Windows (PowerShell):
& .\.venv\bin\Activate.ps1
# Windows (CMD):
.venv\bin\activate.bat
# Linux/macOS/Git Bash:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database setup
Run the database migrations and create a superuser account:

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations to SQLite
python manage.py migrate

# Create an administrator account
python manage.py createsuperuser
```

### 4. Running the Web Server
Launch the development server:
```bash
python manage.py runserver
```
Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser. Use your superuser credentials to log in.

---

## 🧪 Running Automated Tests
The project features a comprehensive test suite covering signals, persistence, validation constraints, redirects, and resets. Run them using:
```bash
python manage.py test
```

---

## 📁 File Structure Overview
* `django_project/` - Project settings, URLs routing, and WSGI/ASGI configurations.
* `privacy/` - Application directory.
  - `models.py` - Database schema containing settings definitions and defaults.
  - `signals.py` - Post-save signal hook auto-creating settings.
  - `views.py` - Login-required view logic handling updates/resets and inputs validation.
  - `tests.py` - Automated test suite.
  - `templates/privacy/` - HTML structure templates (`base.html`, `privacy_settings.html`, `login.html`).
  - `static/privacy/` - UI CSS variables, animations (`css/style.css`), and Vanilla JS state tracking (`js/script.js`).
