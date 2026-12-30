# TastyCorner: Food Truck Ordering App

A Flask web app for ordering from a food truck. Customers sign up, browse the menu, flag allergies on each item, pick a tip, and check out with delivery fees and Louisiana tax calculated for them. Staff get a separate employee view for managing orders and deliveries.

Built as a term project for CS120 at Grambling State University.

## Features

- **Accounts**: sign up and sign in, with hashed passwords
- **Menu and cart**: browse items, add and remove, see the running total
- **Allergy tracking**: mark allergies (peanuts, gluten, dairy, shellfish, soy) per item
- **Tips**: 2%, 5%, 10%, 20%, a custom amount, or none
- **Checkout math**: delivery fee plus Louisiana tax, calculated at checkout
- **Orders**: saved to CSV, with receipts generated as PDFs
- **Employee system**: staff accounts, order queue, and delivery tracking
- **Shuttle and route modules**: delivery route planning

## Tech

Python, Flask, SQLite, CSV storage, ReportLab for receipts, HTML and CSS templates.

## Running it

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in a browser.

To create sample records to play with:

```bash
python create_sample_data.py
python create_sample_employees.py
```

## Notes

- **Data files are not in this repo.** The menu, orders, users, and employee databases hold local test records, so they stay out of version control. The sample data scripts above rebuild them.
- **Set your own secret key** before running this anywhere public. The one in `ordering_app.py` is a placeholder.
- **Payments are not implemented.** Checkout math runs locally, with a placeholder where a payment provider would go.

## Layout

```
app.py                 WSGI entry and hosted availability check
ordering_app.py        Flask ordering app and routes
employee_system.py     staff accounts and order queue
shuttle_system.py      delivery and shuttle routes
enhanced_features.py   extra ordering features
backend/               route helpers and solvers
templates/, static/    pages and assets
docs/                  design notes and feature write-ups
```
