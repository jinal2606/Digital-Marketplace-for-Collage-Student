import unittest
import sqlite3
import os
from werkzeug.security import check_password_hash, generate_password_hash
from app import app
from database import get_db
from test_db_helper import IsolatedTestDB

class TestDigitalMarketplace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._test_db = IsolatedTestDB()
        cls._test_db.setup()
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        cls._test_db.teardown()

    def setUp(self):
        db = get_db()
        db.execute("DELETE FROM users WHERE email = 'newstudent@college.com'")
        db.execute("DELETE FROM email_otp WHERE email = 'newstudent@college.com'")
        db.execute("DELETE FROM reviews WHERE user_id = 4 AND product_id = 1")
        db.commit()
        db.close()

    def test_01_schema_and_keys(self):
        """Verify all 11 required tables, integer PKs, and foreign key connections."""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = set(r[0] for r in cursor.fetchall())

        required_tables = {
            'users', 'categories', 'products', 'cart', 'cart_items',
            'orders', 'order_items', 'wishlist', 'reviews', 'messages', 'payments'
        }
        self.assertTrue(required_tables.issubset(tables), f"Missing tables: {required_tables - tables}")

        # Check INTEGER primary keys
        for t in required_tables:
            cursor.execute(f"PRAGMA table_info({t});")
            cols = cursor.fetchall()
            pk_col = next((c for c in cols if c[5] == 1), None)
            self.assertIsNotNone(pk_col, f"Table {t} has no primary key")
            self.assertIn("INT", pk_col[2].upper(), f"Table {t} primary key {pk_col[1]} is not INTEGER")

        # 4. Product.seller_id -> users(user_id) & Product.category_id -> categories(category_id)
        cursor.execute("PRAGMA foreign_key_list(products);")
        prod_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(prod_fks.get('seller_id'), ('users', 'user_id'))
        self.assertEqual(prod_fks.get('category_id'), ('categories', 'category_id'))

        # 6. Cart and Cart_Item separate tables
        cursor.execute("PRAGMA foreign_key_list(cart_items);")
        cart_item_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(cart_item_fks.get('cart_id'), ('cart', 'cart_id'))
        self.assertEqual(cart_item_fks.get('product_id'), ('products', 'product_id'))

        # 7. Order and Order_Item separate tables
        cursor.execute("PRAGMA foreign_key_list(order_items);")
        order_item_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(order_item_fks.get('order_id'), ('orders', 'order_id'))
        self.assertEqual(order_item_fks.get('product_id'), ('products', 'product_id'))

        # 9. Connect Review directly to User and Product, NOT to Wishlist
        cursor.execute("PRAGMA foreign_key_list(reviews);")
        review_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(review_fks.get('user_id'), ('users', 'user_id'))
        self.assertEqual(review_fks.get('product_id'), ('products', 'product_id'))
        self.assertNotIn('wishlist_id', review_fks)

        # 10. Connect Message to User using sender_id and receiver_id
        cursor.execute("PRAGMA foreign_key_list(messages);")
        msg_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(msg_fks.get('sender_id'), ('users', 'user_id'))
        self.assertEqual(msg_fks.get('receiver_id'), ('users', 'user_id'))

        # 11. Connect Payment to Order
        cursor.execute("PRAGMA foreign_key_list(payments);")
        payment_fks = {fk[3]: (fk[2], fk[4]) for fk in cursor.fetchall()}
        self.assertEqual(payment_fks.get('order_id'), ('orders', 'order_id'))

        db.close()

    def test_02_password_hashing_and_user_roles(self):
        """Verify User.role identifies Student and Admin, and passwords are hash encrypted."""
        db = get_db()
        users = db.execute("SELECT email, password, role FROM users").fetchall()
        db.close()

        self.assertGreaterEqual(len(users), 2)
        roles = set(u['role'] for u in users)
        self.assertIn('Admin', roles)
        self.assertIn('Student', roles)

        # Confirm passwords are valid hashes
        for u in users:
            self.assertTrue(
                u['password'].startswith('scrypt:') or u['password'].startswith('pbkdf2:'),
                f"Password for {u['email']} is not hashed!"
            )

    def test_03_auth_flow(self):
        """Test registration, OTP verification, login with hashed passwords, and logout."""
        # 1. Register new student -> Generates OTP and sends email
        res = self.client.post('/register', data={
            'name': 'Test New Student',
            'email': 'newstudent@college.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'phone': '9123456789',
            'role': 'Student'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Verify Your Email', res.data)

        db = get_db()
        pending = db.execute("SELECT * FROM email_otp WHERE email='newstudent@college.com'").fetchone()
        self.assertIsNotNone(pending)

        # 2. Verify OTP to complete account creation
        # Generate known OTP for testing verification
        test_otp = '456789'
        db.execute("UPDATE email_otp SET otp_hash = ? WHERE email = 'newstudent@college.com'",
                   (generate_password_hash(test_otp),))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = 'newstudent@college.com'

        verify_res = self.client.post('/verify-otp', data={'otp': test_otp}, follow_redirects=True)
        self.assertEqual(verify_res.status_code, 200)
        self.assertIn(b'Email verified successfully', verify_res.data)

        db = get_db()
        new_u = db.execute("SELECT * FROM users WHERE email='newstudent@college.com'").fetchone()
        self.assertIsNotNone(new_u)
        self.assertEqual(new_u['role'], 'Student')
        self.assertEqual(new_u['is_verified'], 1)
        self.assertTrue(check_password_hash(new_u['password'], 'password123'))

        # Automatic cart creation check
        new_cart = db.execute("SELECT * FROM cart WHERE user_id = ?", (new_u['user_id'],)).fetchone()
        self.assertIsNotNone(new_cart)
        db.close()

        # 3. Direct Login with Email + Password (no OTP step)
        login_res = self.client.post('/login', data={
            'email': 'newstudent@college.com',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Test New Student', login_res.data)
        self.assertNotIn(b'Verify Your Sign-In', login_res.data)

        # 4. Logout and test Login with Mobile Number + Password
        logout_res = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(logout_res.status_code, 200)

        phone_login_res = self.client.post('/login', data={
            'email': '9123456789',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(phone_login_res.status_code, 200)
        self.assertIn(b'Test New Student', phone_login_res.data)
        self.client.get('/logout', follow_redirects=True)

    def test_04_sell_branch_flow(self):
        """Test SELL branch: Enter details -> Validate/verify -> Product posted & listed -> DB updated."""
        # Login as student Rahul
        with self.client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['name'] = 'Rahul Sharma'
            sess['email'] = 'rahul@college.com'
            sess['role'] = 'Student'
            sess['profile'] = 'default_avatar.png'

        # 1. Test validation error (negative price or empty title)
        invalid_res = self.client.post('/add_product', data={
            'product_name': 'No',
            'category_id': '1',
            'price': '-50',
            'condition': 'Good',
            'description': 'Invalid test item'
        }, follow_redirects=True)
        self.assertIn(b'Product name must be at least 3 characters', invalid_res.data)

        # 2. Valid Sell submission
        valid_res = self.client.post('/add_product', data={
            'product_name': 'Automata & Formal Languages Textbook',
            'category_id': '1',
            'price': '320.00',
            'condition': 'Like New',
            'description': 'Semester 4 computer science textbook, complete diagrams and exercises.'
        }, follow_redirects=True)
        self.assertEqual(valid_res.status_code, 200)
        self.assertIn(b'Automata &amp; Formal Languages Textbook', valid_res.data)

        # Verify in database
        db = get_db()
        p = db.execute(
            "SELECT * FROM products WHERE product_name='Automata & Formal Languages Textbook'"
        ).fetchone()
        self.assertIsNotNone(p)
        self.assertEqual(p['seller_id'], 2)
        self.assertEqual(p['status'], 'available')
        self.assertEqual(p['price'], 320.00)

        # Clean up test listing so database stays clean
        db.execute("DELETE FROM products WHERE product_id = ?", (p['product_id'],))
        db.commit()
        db.close()

    def test_05_buy_branch_flow(self):
        """Test BUY branch: Search/Filter -> Found? -> View details -> Add to Cart -> Checkout -> Payment -> Order & Sold status."""
        # 1. Search products (Found = Yes)
        res_found = self.client.get('/products?search=Casio')
        self.assertEqual(res_found.status_code, 200)
        self.assertIn(b'Casio FX-991EX', res_found.data)

        # 2. Search products (Found = No -> Search Again loop check)
        res_not_found = self.client.get('/products?search=NonExistentSuperItem12345')
        self.assertEqual(res_not_found.status_code, 200)
        self.assertIn(b'No Products Found', res_not_found.data)
        self.assertIn(b'Search Again', res_not_found.data)

        # 3. View Product Details
        detail_res = self.client.get('/product/2')
        self.assertEqual(detail_res.status_code, 200)
        self.assertIn(b'Casio FX-991EX', detail_res.data)

        # 4. Add to Cart (Priya user_id=3 buys Casio product_id=2 sold by Rahul user_id=2)
        with self.client.session_transaction() as sess:
            sess['user_id'] = 3
            sess['name'] = 'Priya Patel'
            sess['email'] = 'priya@college.com'
            sess['role'] = 'Student'
            sess['profile'] = 'default_avatar.png'

        add_cart_res = self.client.post('/cart/add/2', data={'quantity': '1'}, follow_redirects=True)
        self.assertEqual(add_cart_res.status_code, 200)

        # Verify item in separate Cart_Item table
        db = get_db()
        cart_row = db.execute("SELECT cart_id FROM cart WHERE user_id = 3").fetchone()
        item_row = db.execute("SELECT * FROM cart_items WHERE cart_id = ? AND product_id = 2", (cart_row['cart_id'],)).fetchone()
        self.assertIsNotNone(item_row)
        self.assertEqual(item_row['quantity'], 1)
        db.close()

        # 5. Checkout & Demo Payment
        checkout_res = self.client.post('/checkout', data={
            'payment_method': 'UPI (Google Pay / PhonePe / Paytm)',
            'meetup_point': 'Central Library Lawn',
            'delivery_note': 'Meet near library gate at 2 PM'
        }, follow_redirects=True)
        self.assertEqual(checkout_res.status_code, 200)
        self.assertIn(b'Receipt for Order', checkout_res.data)

        # Verify DB updates: Order, Order_Items, Payment, and Product marked as 'sold'
        db = get_db()
        latest_order = db.execute("SELECT * FROM orders WHERE buyer_id = 3 ORDER BY order_id DESC LIMIT 1").fetchone()
        self.assertIsNotNone(latest_order)
        oid = latest_order['order_id']

        order_item = db.execute("SELECT * FROM order_items WHERE order_id = ? AND product_id = 2", (oid,)).fetchone()
        self.assertIsNotNone(order_item)
        self.assertEqual(order_item['quantity'], 1)

        payment = db.execute("SELECT * FROM payments WHERE order_id = ?", (oid,)).fetchone()
        self.assertIsNotNone(payment)
        self.assertEqual(payment['amount'], latest_order['total_amount'])
        self.assertEqual(payment['status'], 'Completed')

        # Product status updated to 'sold'
        casio_prod = db.execute("SELECT status FROM products WHERE product_id = 2").fetchone()
        self.assertEqual(casio_prod['status'], 'sold')

        # Cart_Items cleared for user
        remaining_cart = db.execute("SELECT COUNT(*) as cnt FROM cart_items WHERE cart_id = ?", (cart_row['cart_id'],)).fetchone()['cnt']
        self.assertEqual(remaining_cart, 0)
        db.close()

    def test_06_direct_review_flow(self):
        """Test Review connects directly to User and Product for verified buyers only."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 4
            sess['name'] = 'Kiran Verma'
            sess['email'] = 'kiran@college.com'
            sess['role'] = 'Student'
            sess['profile'] = 'default_avatar.png'

        # 1. Unpurchased user cannot review
        blocked_res = self.client.post('/review/add/1', data={
            'rating': '5',
            'comment': 'Unverified attempt.'
        }, follow_redirects=True)
        self.assertIn(b'Only verified buyers', blocked_res.data)

        # 2. Record an eligible order for Kiran (user_id=4) buying product_id=1
        db = get_db()
        cur = db.execute(
            "INSERT INTO orders (buyer_id, total_amount, meetup_point, status) VALUES (4, 380.00, 'Central Library Lawn', 'Confirmed')"
        )
        oid = cur.lastrowid
        db.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES (?, 1, 1, 380.00)",
            (oid,)
        )
        db.commit()
        db.close()

        review_res = self.client.post('/review/add/1', data={
            'rating': '5',
            'comment': 'Clean textbook, very fast handover near cafeteria.'
        }, follow_redirects=True)
        self.assertEqual(review_res.status_code, 200)

        db = get_db()
        rev = db.execute(
            "SELECT * FROM reviews WHERE user_id = 4 AND product_id = 1 ORDER BY review_id DESC LIMIT 1"
        ).fetchone()
        self.assertIsNotNone(rev)
        self.assertEqual(rev['rating'], 5)
        self.assertEqual(rev['comment'], 'Clean textbook, very fast handover near cafeteria.')

        # 3. Duplicate review prevented
        dup_res = self.client.post('/review/add/1', data={
            'rating': '4',
            'comment': 'Second review attempt.'
        }, follow_redirects=True)
        self.assertIn(b'already reviewed', dup_res.data)

        # Cleanup temporary test order and review
        db.execute("DELETE FROM reviews WHERE review_id = ?", (rev['review_id'],))
        db.execute("DELETE FROM orders WHERE order_id = ?", (oid,))
        db.commit()
        db.close()

    def test_07_direct_messaging_flow(self):
        """Test Message connects via sender_id and receiver_id."""
        with self.client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['name'] = 'Rahul Sharma'
            sess['email'] = 'rahul@college.com'
            sess['role'] = 'Student'
            sess['profile'] = 'default_avatar.png'

        msg_res = self.client.post('/messages', data={
            'receiver_id': '3',
            'message': 'Thanks for buying the calculator, enjoy your semester!'
        }, follow_redirects=True)
        self.assertEqual(msg_res.status_code, 200)

        db = get_db()
        msg = db.execute("""
            SELECT * FROM messages 
            WHERE sender_id = 2 AND receiver_id = 3 
            ORDER BY message_id DESC LIMIT 1
        """).fetchone()
        self.assertIsNotNone(msg)
        self.assertIn('calculator', msg['message'])

        # Clean up test message
        db.execute("DELETE FROM messages WHERE message_id = ?", (msg['message_id'],))
        db.commit()
        db.close()

    def test_08_admin_role_and_management(self):
        """Test Admin role access control and moderation features."""
        # 1. Non-admin blocked from /admin
        with self.client.session_transaction() as sess:
            sess['user_id'] = 2
            sess['name'] = 'Rahul Sharma'
            sess['email'] = 'rahul@college.com'
            sess['role'] = 'Student'

        unauthorized_res = self.client.get('/admin', follow_redirects=True)
        self.assertIn(b'Access denied', unauthorized_res.data)

        # 2. Admin access permitted
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['name'] = 'Admin User'
            sess['email'] = 'admin@college.com'
            sess['role'] = 'Admin'

        admin_res = self.client.get('/admin')
        self.assertEqual(admin_res.status_code, 200)
        self.assertIn(b'Admin Control Center', admin_res.data)

        # 3. Admin categories
        cat_res = self.client.post('/admin/categories', data={
            'action': 'add',
            'category_name': 'Test Musical Gear',
            'description': 'Guitars, keyboards, flutes'
        }, follow_redirects=True)
        self.assertIn(b'Test Musical Gear', cat_res.data)

        # Clean up test category
        db = get_db()
        db.execute("DELETE FROM categories WHERE category_name = 'Test Musical Gear'")
        db.commit()
        db.close()

if __name__ == '__main__':
    unittest.main()
