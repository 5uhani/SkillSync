import time

from app import create_app
from app.extensions import db
from app.models import User, UserRole, Role
from app.services.auth_service import hash_password


print("\n========== APP START ==========")

start = time.perf_counter()

print("[1] Creating Flask app...")
t = time.perf_counter()

app = create_app()

print(f"[1] create_app() completed in {time.perf_counter() - t:.3f} seconds")

with app.app_context():

    # Make sure tables and the base roles exist (fresh databases are empty).
    from init_db import seed
    seed()

    print("\n========== USER CREATION ==========")

    # --------------------------------------------------
    # HASH PASSWORD
    # --------------------------------------------------
    print("[2] Starting password hashing...")
    t = time.perf_counter()

    password_hash = hash_password("Test@123")

    print(f"[2] Password hashing completed in {time.perf_counter() - t:.3f} seconds")
    print("[2] Hash length:", len(password_hash))

    # --------------------------------------------------
    # CREATE USER OBJECT
    # --------------------------------------------------
    print("[3] Creating User object...")
    t = time.perf_counter()

    user = User(
        employee_code="EMP003",
        full_name="Test Employee",
        email="employee@test.com",
        password_hash=password_hash,
        is_active=True
    )

    print(f"[3] User object created in {time.perf_counter() - t:.3f} seconds")

    # --------------------------------------------------
    # ADD USER TO SESSION
    # --------------------------------------------------
    print("[4] Adding user to DB session...")
    t = time.perf_counter()

    db.session.add(user)

    print(f"[4] db.session.add() completed in {time.perf_counter() - t:.3f} seconds")

    # --------------------------------------------------
    # FLUSH
    # --------------------------------------------------
    print("[5] Starting db.session.flush()...")
    print("    >>> If it hangs here, the problem is probably DATABASE/SQL/LOCK.")

    t = time.perf_counter()

    db.session.flush()

    print(f"[5] db.session.flush() completed in {time.perf_counter() - t:.3f} seconds")
    print("[5] User ID:", user.user_id)

    # --------------------------------------------------
    # FIND ROLE
    # --------------------------------------------------
    print("[6] Searching for EMPLOYEE role...")
    print("    >>> If it hangs here, the problem is probably DATABASE QUERY.")

    t = time.perf_counter()

    role = Role.query.filter_by(role_name="EMPLOYEE").first()

    print(f"[6] Role query completed in {time.perf_counter() - t:.3f} seconds")

    # --------------------------------------------------
    # ROLE CHECK
    # --------------------------------------------------
    if role is None:

        print("[7] EMPLOYEE role NOT FOUND")

        print("[7] Rolling back transaction...")
        t = time.perf_counter()

        db.session.rollback()

        print(f"[7] Rollback completed in {time.perf_counter() - t:.3f} seconds")

    else:

        print("[7] Role found!")
        print("[7] Role ID:", role.role_id)
        print("[7] Role name:", role.role_name)

        # --------------------------------------------------
        # CREATE USER ROLE
        # --------------------------------------------------
        print("[8] Creating UserRole object...")
        t = time.perf_counter()

        user_role = UserRole(
            user_id=user.user_id,
            role_id=role.role_id
        )

        print(f"[8] UserRole object created in {time.perf_counter() - t:.3f} seconds")

        # --------------------------------------------------
        # ADD USER ROLE
        # --------------------------------------------------
        print("[9] Adding UserRole to session...")
        t = time.perf_counter()

        db.session.add(user_role)

        print(f"[9] UserRole added in {time.perf_counter() - t:.3f} seconds")

        # --------------------------------------------------
        # COMMIT
        # --------------------------------------------------
        print("[10] Starting db.session.commit()...")
        print("     >>> If it hangs here, check DATABASE/CONSTRAINTS/LOCKS.")

        t = time.perf_counter()

        db.session.commit()

        print(f"[10] COMMIT completed in {time.perf_counter() - t:.3f} seconds")

        print("\n========== SUCCESS ==========")
        print("Employee Code: EMP003")
        print("Password: Test@123")
        print("User ID:", user.user_id)
        print("Role:", role.role_name)

print("\nTotal execution time:", round(time.perf_counter() - start, 3), "seconds")
print("================================")