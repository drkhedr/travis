# Travis: tour packages and bookings

A Django web app for a travel agency. Visitors browse destinations and travel packages, see photos,
price options and reviews, and signed-in users book a package and track their bookings. Staff manage
everything from the Django admin.

## Features

- **Destinations and packages:** a package can cover several destinations, with a photo gallery and
  price options by hotel rating (3-star to luxury resort), with optional discounts
- **Booking flow:** pick a price option, book, see a confirmation page, and find every booking under
  **My bookings**
- **Reviews** on packages from signed-in users
- **Accounts:** sign up, sign in, account settings and password change
- **Contact form** on the home page
- **Admin** for destinations, packages, images, prices, reviews and bookings

## Tech stack

Python 3.12 · Django 6 · SQLite (development) · Django templates · Tailwind CSS with daisyUI · Pillow
for image uploads

## Project layout

| App | What it holds |
| --- | --- |
| `core` | Home page and contact form |
| `plans` | Destinations, packages, images, price options, reviews and bookings |
| `users` | Sign up, sign in, account settings and password change |
| `tours` | Project settings and root URLs |

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate          # on Windows: .venv\Scripts\activate
pip install -r requirements.txt    # or: pipenv install
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```

Open http://127.0.0.1:8000.

## Settings for production

Local development works with no setup. On a server, set these environment variables
(an example is in `.env.example`):

| Variable | Meaning |
| --- | --- |
| `DJANGO_SECRET_KEY` | A long random secret |
| `DJANGO_DEBUG` | `0` to turn debug mode off |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated domain names the site answers on |
