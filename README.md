# 🌱 Smart Irrigation System

A Django-based web application for managing crop information and irrigation schedules, with a weather module to support irrigation planning.

## ✨ Features

- 👤 **User accounts:** User-facing account functionality.
- 🌾 **Crop management:** Organize and manage crop information.
- 💧 **Irrigation scheduling:** Manage irrigation schedules through the web interface.
- 🌦️ **Weather module:** Weather-related functionality to support irrigation decisions.
- 🖥️ **Web interface:** Django templates with HTML, CSS, and JavaScript.
- 🗄️ **Database:** SQLite for local development; deployment configuration is included in the repository.

> The repository structure indicates these modules. Specific automation, sensor hardware, and external weather-data behavior depend on the implementation and configuration in the code.

## 🛠️ Tech Stack

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript, Django templates
- **Local database:** SQLite
- **Deployment-related packages/configuration:** Gunicorn, WhiteNoise, PostgreSQL driver, `render.yaml`

## 📁 Project Structure

```text
smart_irrigation_system/
├── config/          # Django project configuration
├── crops/           # Crop-related application
├── irrigation/      # Irrigation-related application
├── templates/       # HTML templates
├── users/           # User/account application
├── weather/         # Weather-related application
├── manage.py        # Django management entry point
├── requirements.txt # Python dependencies
├── build.sh         # Build script
├── render.yaml      # Deployment configuration
└── db.sqlite3       # SQLite database used in the repository
```

## 🚀 Getting Started

### 📋 Prerequisites

- Python 3.10 or newer (use a Python version compatible with the pinned dependencies)
- pip

### 1. Clone the repository

```bash
git clone https://github.com/sanjayadithya08-stack/smart_irrigation_system.git
cd smart_irrigation_system
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```bat
py -m venv venv
venv\Scripts\activate.bat
```

**macOS/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account (optional)

```bash
python manage.py createsuperuser
```

Follow the prompts to create the account.

### 6. Start the development server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## ⚙️ Configuration

The repository includes `render.yaml` and packages related to deployment. Review `config/settings.py`, `render.yaml`, and the application's environment-variable requirements before deploying. Keep secret keys and credentials out of source control; configure production secrets through environment variables.

## 🧰 Useful Django Commands

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## 📝 Notes

- The SQLite database file is included in the repository, but for a clean local setup you should run migrations.
- A virtual environment is machine-specific and should generally not be committed. Install dependencies from `requirements.txt` instead.
- The exact project behavior is defined by the code in the application modules.

## 📄 License

No license is specified here. Add a license file if you intend to define terms for reuse and distribution.
