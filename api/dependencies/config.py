"""db name must exist on individual system,
password is related to the one made on own system"""
import os


class conf:
    db_host = os.getenv("DB_HOST", "localhost")
    db_name = os.getenv("DB_NAME", "restaurant_ordering_api")
    db_port = int(os.getenv("DB_PORT", "3306"))
    db_user = os.getenv("DB_USER", "root")
    db_password = os.getenv("DB_PASSWORD", "YOURPASSWORD")
    database_url = os.getenv("DATABASE_URL")  # optional full override
    app_host = "localhost"
    app_port = 8000