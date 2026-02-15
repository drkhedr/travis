# New Tour

A Django web app for managing tour packages and bookings. Users can browse destinations, view package details, and place bookings while administrators manage packages and related data.

## Tech stack

- Python
- Django
- SQLite (default dev database)
- HTML templates
- Tailwind CSS
- daisyUI

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:
   - If using Pipenv: `pipenv install`
   - If using pip: `pip install -r requirements.txt` (create one if needed)
3. Apply migrations:
   - `python manage.py migrate`
4. Create an admin user (optional):
   - `python manage.py createsuperuser`
5. Run the development server:
   - `python manage.py runserver`

## Notes

- Update database settings in `tours/settings.py` if you want a different database backend.
