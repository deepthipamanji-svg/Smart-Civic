# Smart Civic Issue Reporting System
Independent prototype, not connected to any government department.

## Setup
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env           # Windows: copy .env.example .env
    python manage.py migrate
    python manage.py seed
    python manage.py createsuperuser   # your demo admin
    python manage.py runserver

Site: http://127.0.0.1:8000  Admin: /admin/

## Roles
Citizens register on the site. In /admin/, set a user's role to Government admin, or to Department staff with a department. No staff-status flag is needed; everyone logs in at /login/.

## Not included
AI image classification (category is chosen manually), duplicate detection, support/comments/feedback screens, map click selection, notification page, About/How It Works/Contact pages, sample complaints.
Before public deployment, add protected media storage and login rate limiting.
