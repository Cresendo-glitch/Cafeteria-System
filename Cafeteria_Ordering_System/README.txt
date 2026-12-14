CAFETERIA ORDER SYSTEM - REDESIGNED VERSION

WHAT CHANGED
- Rebuilt the client interface with a warm orange-and-cream visual style.
- Added six matching AI-generated menu photos for the six starter menu items.
- Improved the login and account registration screens.
- Added hover feedback to buttons and menu cards.
- Kept the working search, quantity controls, add-to-cart, cart removal,
  place-order, order history, and pending-order cancellation features.
- Kept vendor order viewing/status updates and vendor menu add/edit/delete.
- Removed unfinished category tabs, Help, Settings, and other reference-only
  controls that did not have working code behind them.

PROJECT FILES
- main.py
- gui.py
- database.py
- models.py
- password.py
- food_images/ (six menu images)

HOW TO RUN
1. Extract the ZIP.
2. Open the extracted Cafeteria_Glass_Design folder in PyCharm.
3. Keep all five .py files and the food_images folder together.
4. Run main.py.

DATABASE NOTE
The project creates cafeteria.db automatically when run for the first time.
If you already have an existing cafeteria.db with your accounts and orders,
copy that file into the project folder before running main.py. Do not delete
your original database. Back it up first.

DEMO ACCOUNTS (only for a fresh database)
Client: client1 / Client123
Vendor: vendor1 / Vendor123
Vendor: vendor2 / Vendor123
Vendor registration key: VENDOR2026

NOTES
- The food photos are AI-generated visual assets.
- Menu names, prices, stock, accounts, and orders continue to come from SQLite.
- The client menu shows photos for the six starter menu items. If you add a
  different item as a vendor, it will show a food placeholder until a matching
  photo is added.
