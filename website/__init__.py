import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()


def create_app():
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.getenv("RENDER"):
        load_dotenv(os.path.join(project_root, ".env"))

    app = Flask(__name__)

    from .turso_db import (
        get_database_uri,
        get_db_mode_label,
        get_engine_options,
        get_turso_config,
        is_cloud_host,
        require_turso_config,
        test_turso_connection,
        use_turso,
    )

    if is_cloud_host():
        require_turso_config()

    secret = os.getenv("SECRET_KEY")
    app.config["SECRET_KEY"] = secret if secret else os.urandom(18)
    app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri(project_root)
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = get_engine_options()
    app.config["SQLALCHEMY_RECORD_QUERIES"] = False
    app.config["SQLALCHEMY_COMMIT_ON_TEARDOWN"] = False

    @app.get("/api/health")
    def api_health():
        """Render health check + Turso connectivity."""
        url, _ = get_turso_config()
        if use_turso() or is_cloud_host():
            ok, detail = test_turso_connection()
            return jsonify({
                "status": "ok" if ok else "error",
                "host": "render" if is_cloud_host() else "local",
                "database": "turso",
                "database_url": url,
                "db_connected": ok,
                "detail": detail,
            }), 200 if ok else 503
        return jsonify({
            "status": "ok",
            "host": "local",
            "database": "sqlite",
            "database_url": app.config["SQLALCHEMY_DATABASE_URI"],
            "db_connected": True,
        })

    from .shop_master import shop_master_bp
    app.register_blueprint(shop_master_bp)

    from .product_master import product_master_bp
    app.register_blueprint(product_master_bp)

    from .shop_product_link import shop_product_link_bp
    app.register_blueprint(shop_product_link_bp)

    from .shop_product_price_link import shop_product_price_link_bp
    app.register_blueprint(shop_product_price_link_bp)

    from .dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp)

    from .calculators import calculators_bp
    app.register_blueprint(calculators_bp)

    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True, compare_type=True)

    with app.app_context():
        if not use_turso() and not is_cloud_host():

            @db.event.listens_for(db.engine, "connect")
            def _sqlite_pragmas(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA journal_mode=WAL;")
                cursor.execute("PRAGMA synchronous=NORMAL;")
                cursor.close()

        if os.getenv("INIT_DB_ON_START", "1") == "1":
            db.create_all()

        print(f"[DB] Using {get_db_mode_label()}")

    return app
