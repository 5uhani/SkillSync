from sqlalchemy import text
from app import create_app
from app.extensions import db

app = create_app()

with app.app_context():
    try:
        result = db.session.execute(text("SELECT 1"))

        print("\nPC1 -> PC2 PostgreSQL connection: OK")
        print("Result:", result.scalar())

    except Exception as error:
        print("\nPC1 -> PC2 PostgreSQL connection FAILED")
        print("Target Database URL:",
              app.config.get("SQLALCHEMY_DATABASE_URI"))
        print("Error Details:", error)