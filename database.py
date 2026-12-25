import sqlite3
import os
from werkzeug.security import generate_password_hash
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'marketplace.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

def get_db():
    db_path = os.environ.get('MARKETPLACE_DB_PATH') or DB_PATH
    conn = sqlite3.connect(db_path, timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def _ensure_column(cursor, table_name, column_name, column_def):
    """Safely adds a column to an existing SQLite table if not already present."""
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = {col[1] for col in cursor.fetchall()}
    if column_name not in columns:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def};")
        print(f"Migrated {table_name} table: added {column_name} column.")


def _migrate_payments_table(conn):
    """Safely migrate legacy payments table to support nullable order_id, user_id, and transaction_id."""
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(payments);")
    cols = {col[1]: col for col in cursor.fetchall()}
    needs_rebuild = (
        'transaction_id' not in cols
        or 'user_id' not in cols
        or 'failure_reason' not in cols
        or (cols.get('order_id') and cols['order_id'][3] == 1)  # order_id NOT NULL
    )
    if not needs_rebuild:
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_order_id_unique
            ON payments(order_id) WHERE order_id IS NOT NULL;
        """)
        return

    cursor.execute("PRAGMA foreign_keys = OFF;")
    cursor.execute("""
        CREATE TABLE payments_new (
            payment_id         INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id           INTEGER,
            user_id            INTEGER,
            transaction_id     VARCHAR(64) NOT NULL UNIQUE,
            amount             DECIMAL(10, 2) NOT NULL CHECK (amount >= 0),
            payment_method     VARCHAR(80) NOT NULL,
            payment_mode       VARCHAR(30) NOT NULL DEFAULT 'Simulated Demo',
            failure_reason     VARCHAR(255),
            payment_date       DATETIME DEFAULT CURRENT_TIMESTAMP,
            status             VARCHAR(30) NOT NULL DEFAULT 'Completed',
            FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
    """)
    existing_rows = cursor.execute("""
        SELECT p.payment_id, p.order_id, o.buyer_id, p.amount, p.payment_method,
               COALESCE(p.payment_mode, 'Simulated Demo') as payment_mode,
               p.payment_date, p.status
        FROM payments p
        LEFT JOIN orders o ON p.order_id = o.order_id
    """).fetchall()
    for r in existing_rows:
        tx_id = f"TXN-CM-LEGACY-{r['payment_id']:06d}"
        cursor.execute("""
            INSERT INTO payments_new
                (payment_id, order_id, user_id, transaction_id, amount, payment_method, payment_mode, failure_reason, payment_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, ?)
        """, (r['payment_id'], r['order_id'], r['buyer_id'], tx_id, r['amount'], r['payment_method'], r['payment_mode'], r['payment_date'], r['status']))

    cursor.execute("DROP TABLE payments;")
    cursor.execute("ALTER TABLE payments_new RENAME TO payments;")
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_order_id_unique
        ON payments(order_id) WHERE order_id IS NOT NULL;
    """)
    cursor.execute("PRAGMA foreign_keys = ON;")
    print("Migrated payments table: added transaction_id, user_id, failure_reason, and nullable order_id.")


def init_db():
    """Initializes the database schema and performs safe non-destructive migrations."""
    conn = get_db()
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        conn.executescript(f.read())

    cursor = conn.cursor()
    _ensure_column(cursor, 'users', 'is_verified', 'INTEGER NOT NULL DEFAULT 1')
    _ensure_column(cursor, 'users', 'department', 'VARCHAR(100)')
    _ensure_column(cursor, 'users', 'semester', 'VARCHAR(30)')
    _ensure_column(cursor, 'users', 'academic_year', 'VARCHAR(30)')
    _ensure_column(cursor, 'users', 'hostel_block', 'VARCHAR(100)')
    _ensure_column(cursor, 'email_otp', 'purpose', "VARCHAR(20) NOT NULL DEFAULT 'signup'")
    _ensure_column(cursor, 'orders', 'meetup_point', "VARCHAR(150) DEFAULT 'Central Library Lawn'")
    _ensure_column(cursor, 'orders', 'delivery_note', 'TEXT')
    _ensure_column(cursor, 'messages', 'product_id', 'INTEGER REFERENCES products(product_id) ON DELETE SET NULL')
    _ensure_column(cursor, 'payments', 'payment_mode', "VARCHAR(30) NOT NULL DEFAULT 'Simulated Demo'")
    _ensure_column(cursor, 'categories', 'icon', "VARCHAR(80) DEFAULT 'fas fa-tag'")
    _ensure_column(cursor, 'categories', 'image', 'VARCHAR(255)')
    _ensure_column(cursor, 'categories', 'is_active', 'INTEGER NOT NULL DEFAULT 1')
    _ensure_column(cursor, 'products', 'is_official', 'INTEGER NOT NULL DEFAULT 0')
    _ensure_column(cursor, 'products', 'is_featured', 'INTEGER NOT NULL DEFAULT 0')
    _ensure_column(cursor, 'products', 'stock_quantity', 'INTEGER NOT NULL DEFAULT 1')
    _migrate_payments_table(conn)

    # Backfill default approved campus meetup locations if table is empty
    if cursor.execute("SELECT COUNT(*) FROM meetup_locations").fetchone()[0] == 0:
        default_locations = [
            ('Central Library Lawn', 'Main entrance lawn beside Central Library steps', 'Central Library'),
            ('College Canteen Entrance', 'Open seating patio outside Student Canteen', 'Student Canteen Block'),
            ('Department Block Reception', 'Ground floor reception helpdesk', 'Academic Block A'),
            ('Hostel Gate 1', 'Security checkpost & visitor bench at Gate 1', 'Hostel Complex'),
            ('Sports Complex', 'Main pavilion entrance near indoor courts', 'Sports Complex'),
        ]
        cursor.executemany(
            "INSERT INTO meetup_locations (location_name, description, campus_building, is_active) VALUES (?, ?, ?, 1)",
            default_locations
        )

    # Backfill product_images for existing products that don't have a row yet
    cursor.execute("""
        INSERT INTO product_images (product_id, filename, is_primary)
        SELECT p.product_id, COALESCE(NULLIF(p.image, ''), 'default_product.png'), 1
        FROM products p
        WHERE NOT EXISTS (
            SELECT 1 FROM product_images pi WHERE pi.product_id = p.product_id
        )
    """)

    conn.commit()
    conn.close()
    print("Database schema initialized successfully.")

def seed_db():
    """Seeds initial categories, users with hashed passwords, products, reviews, and messages."""
    init_db()
    conn = get_db()
    c = conn.cursor()

    # Check if users already seeded
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        print("Seeding initial data...")

        # 1. Users (Role: Student / Admin) - All passwords hashed, is_verified=1
        users = [
            # name, email, password_hash, phone, profile, role, is_active, is_verified
            ('Admin User', 'admin@college.com', generate_password_hash('admin123'), '9876543210', 'default_avatar.png', 'Admin', 1, 1),
            ('Rahul Sharma', 'rahul@college.com', generate_password_hash('rahul123'), '9876543211', 'default_avatar.png', 'Student', 1, 1),
            ('Priya Patel', 'priya@college.com', generate_password_hash('priya123'), '9876543212', 'default_avatar.png', 'Student', 1, 1),
            ('Kiran Verma', 'kiran@college.com', generate_password_hash('kiran123'), '9876543213', 'default_avatar.png', 'Student', 1, 1),
            ('Aman Singh', 'aman@college.com', generate_password_hash('aman123'), '9876543214', 'default_avatar.png', 'Student', 1, 1),
        ]
        c.executemany(
            """INSERT INTO users (name, email, password, phone, profile, role, is_active, is_verified) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            users
        )

        # 2. Categories
        categories = [
            ('Books & Study Material', 'Engineering, Medical, Science, Management textbooks & semester notes'),
            ('Electronics & Gadgets', 'Calculators, laptops, chargers, headphones, and electronic kits'),
            ('Stationery & Art Supplies', 'Drafting tools, geometry sets, notebooks, markers, drawing boards'),
            ('College Wear & Uniforms', 'College hoodies, lab coats, sports kits, and formal wear'),
            ('Sports & Fitness Gear', 'Badminton rackets, cricket kits, gym gear, and footballs'),
            ('Lab Equipment & Kits', 'Breadboards, Arduino kits, dissection kits, lab safety gear'),
        ]
        c.executemany(
            "INSERT INTO categories (category_name, description) VALUES (?, ?)",
            categories
        )

        # 3. Products (seller_id, category_id, product_name, description, price, condition, image, status)
        products = [
            (
                2, 1, 'Engineering Mathematics - Higher Edition (B.S. Grewal)',
                'Standard 44th edition for semester 1-4. Neat condition, notes highlighted with pencil.',
                380.00, 'Like New', 'prod_1_bs_grewal.jpg', 'available'
            ),
            (
                2, 2, 'Casio FX-991EX Classwiz Scientific Calculator',
                'Advanced 552 functions, solar powered + battery. Needed for engineering exams.',
                850.00, 'Good', 'prod_2_casio_calc.jpg', 'available'
            ),
            (
                3, 3, 'Complete Engineering Drawing Mini Drafter & Sheet Container',
                'Omega mini drafter with clamp, sheet tube container, clips and set squares.',
                420.00, 'Like New', 'prod_3_mini_drafter.png', 'available'
            ),
            (
                3, 1, 'Data Structures & Algorithms in Python (Goodrich)',
                'Excellent reference book for 3rd semester CSE/IT. Barely used.',
                490.00, 'New', 'prod_4_dsa_python.png', 'available'
            ),
            (
                4, 2, 'Arduino Uno R3 Starter Kit with Sensors & Jumper Wires',
                'Includes Arduino Uno board, breadboard, ultrasonic sensor, RFID, servo motor & LEDs.',
                750.00, 'Good', 'prod_5_arduino_kit.png', 'available'
            ),
            (
                4, 4, 'College Campus Varsity Winter Hoodie (Size L)',
                'Navy blue fleece college hoodie, very warm and comfortable, gently used one semester.',
                450.00, 'Good', 'prod_6_varsity_hoodie.png', 'available'
            ),
            (
                5, 5, 'Yonex Nanoray Carbon Light Badminton Racket + Cover',
                'Pre-strung at 24 lbs with BG65 string. Great smash control and light grip.',
                650.00, 'Good', 'prod_7_badminton_racket.jpg', 'available'
            ),
            (
                5, 6, 'Digital Multimeter with Probes & 9V Battery',
                'Digital multimeter for electronics lab experiments. Measures AC/DC voltage, resistance.',
                250.00, 'Like New', 'prod_8_multimeter.png', 'available'
            ),
            (
                2, 1, 'Concepts of Physics by H.C. Verma (Vol 1 & 2 Combo)',
                'Classic physics guide for foundational engineering courses. Both volumes together.',
                500.00, 'Good', 'prod_9_hc_verma.png', 'available'
            ),
        ]
        c.executemany(
            """INSERT INTO products 
               (seller_id, category_id, product_name, description, price, condition, image, status) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            products
        )

        # 4. Direct Reviews (Connected directly to User and Product, NOT Wishlist)
        reviews = [
            (3, 1, 5, 'Extremely helpful book for passing engineering exams! Clean pages.', '2026-11-20 10:15:00'),
            (4, 2, 5, 'Authentic Casio calculator. All matrix and equation modes work perfectly.', '2026-11-21 14:30:00'),
            (2, 4, 4, 'Great condition DSA book. Helped me ace my lab exam.', '2026-11-22 09:45:00'),
            (5, 5, 5, 'Kit came with all sensor components in good working order.', '2026-11-23 16:20:00'),
        ]
        c.executemany(
            """INSERT INTO reviews (user_id, product_id, rating, comment, review_date) 
               VALUES (?, ?, ?, ?, ?)""",
            reviews
        )

        # 5. Direct Messages (Connected via sender_id and receiver_id)
        messages = [
            (3, 2, 'Hi Rahul, is the Casio FX-991EX calculator still available for pickup?', '2026-11-22 11:00:00', 'read'),
            (2, 3, 'Yes Priya! You can collect it near the library or hostel block C.', '2026-11-22 11:05:00', 'read'),
            (4, 3, 'Hey Priya, do you still have the engineering mini drafter set?', '2026-11-23 15:20:00', 'unread'),
        ]
        c.executemany(
            """INSERT INTO messages (sender_id, receiver_id, message, sent_date, status) 
               VALUES (?, ?, ?, ?, ?)""",
            messages
        )

        # 6. Sample Wishlist items
        wishlist_items = [
            (2, 4), # Rahul wishes for DSA book
            (3, 2), # Priya wishes for Casio calculator
            (4, 7), # Kiran wishes for Badminton racket
        ]
        c.executemany(
            "INSERT INTO wishlist (user_id, product_id) VALUES (?, ?)",
            wishlist_items
        )

        # 7. Sample Completed Order with Order_Item and Payment (Connected directly to Order)
        c.execute(
            "INSERT INTO orders (buyer_id, total_amount, status, order_date) VALUES (?, ?, 'Confirmed', ?)",
            (5, 250.00, '2026-11-23 17:00:00')
        )
        sample_order_id = c.lastrowid

        # Insert Order_Item
        c.execute(
            """INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) 
               VALUES (?, ?, ?, ?)""",
            (sample_order_id, 8, 1, 250.00)
        )

        # Insert Payment connected to Order
        c.execute(
            """INSERT INTO payments (order_id, user_id, transaction_id, amount, payment_method, payment_mode, payment_date, status) 
               VALUES (?, ?, 'TXN-CM-SEED-000001', ?, ?, 'Simulated Demo', ?, 'Completed')""",
            (sample_order_id, 5, 250.00, 'UPI (Google Pay / PhonePe)', '2026-11-23 17:02:00')
        )

        conn.commit()
        print("Database seeded with sample data successfully.")
    else:
        print("Database already contains data.")

    conn.close()

if __name__ == '__main__':
    seed_db()
