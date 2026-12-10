# RouteMate – Phase 1 (Foundation)

Django 5 + PostgreSQL. Apps: accounts, buses, routes (Route + Trip), bookings, payments, dashboard.

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # edit DB credentials
createdb routemate                                    # or create via pgAdmin
python manage.py makemigrations accounts buses routes bookings payments
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
Admin at /admin/ (manager / Manager@123). Demo logins: driver1 / Driver@123, passenger / Passenger@123.

## Seat double-booking protection
`PassengerDetails` has a partial unique constraint on (trip, seat) where `is_active=True`, so PostgreSQL itself
rejects duplicates. Phase 3 wraps booking in `transaction.atomic()` with `select_for_update()` on the trip.
