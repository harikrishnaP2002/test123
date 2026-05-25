"""
Create tables on the active database (local OR Turso - depends on .env).

  Local only:  TURSO_AUTH_TOKEN empty  → database.db
  Turso cloud:  valid TURSO_AUTH_TOKEN in .env

To push models to Turso specifically, use:
  python migrate_to_turso.py
"""
from website import create_app, db
from website.models import (
    LogMaster,
    ProductMaster,
    ShopMaster,
    ShopProductLink,
    ShopProductPriceLink,
)
from website.turso_db import get_db_mode_label, use_turso

app = create_app()

with app.app_context():
    print(f"Database: {get_db_mode_label()}")
    if not use_turso():
        print("Tip: To create tables on Turso, set TURSO_AUTH_TOKEN in .env")
        print("     then run: python migrate_to_turso.py\n")

    print("Creating all database tables...")
    db.create_all()
    print("Database tables created successfully!")
    print("\nTables:")
    for name in (
        "shop_master",
        "product_master",
        "shop_product_link",
        "shop_product_price_link",
        "log_master",
    ):
        print(f"  - {name}")
