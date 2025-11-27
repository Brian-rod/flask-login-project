from app import db, create_app, User
app = create_app()
with app.app_context():
    db.create_all()
    print("Tablas creadas.")
