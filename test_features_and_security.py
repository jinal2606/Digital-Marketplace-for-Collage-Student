import io
import os
import re
import unittest
from datetime import datetime, timedelta
from PIL import Image
from werkzeug.security import check_password_hash, generate_password_hash

from app import app, UPLOAD_FOLDER
from database import get_db, init_db, seed_db
from test_db_helper import IsolatedTestDB


def _make_png_bytes(color=(79, 70, 229)):
    buf = io.BytesIO()
    img = Image.new('RGB', (40, 40), color=color)
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf


class TestFeaturesAndSecurity(unittest.TestCase):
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
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['WTF_CSRF_ENABLED'] = False
        with self.client.session_transaction() as sess:
            sess.clear()
        db = get_db()
        db.execute("DELETE FROM email_otp WHERE email LIKE 'phase5_%@college.com' OR email = 'rahul@college.com'")
        db.execute("DELETE FROM users WHERE email LIKE 'phase5_%@college.com'")
        db.execute("DELETE FROM products WHERE product_name LIKE 'Phase5 %'")
        db.execute("DELETE FROM messages WHERE message LIKE 'Phase5 %'")
        db.execute("DELETE FROM wishlist WHERE user_id IN (2, 3, 4) AND product_id = 1")
        db.commit()
        db.close()

    def tearDown(self):
        db = get_db()
        db.execute("DELETE FROM products WHERE product_name LIKE 'Phase5 %'")
        db.execute("DELETE FROM messages WHERE message LIKE 'Phase5 %'")
        db.execute("DELETE FROM email_otp WHERE email LIKE 'phase5_%@college.com'")
        db.execute("DELETE FROM users WHERE email LIKE 'phase5_%@college.com'")
        db.commit()
        db.close()

    def _login_session(self, user_id, name, email, role='Student'):
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_id
            sess['name'] = name
            sess['email'] = email
            sess['role'] = role
            sess['profile'] = 'default_avatar.png'

    def test_01_public_register_ignores_admin_role(self):
        """Public registration must always create Student accounts even if role=Admin is submitted."""
        email = 'phase5_rolecheck@college.com'
        res = self.client.post('/register', data={
            'name': 'Role Probe Student',
            'email': email,
            'password': 'password123',
            'confirm_password': 'password123',
            'phone': '9000000001',
            'role': 'Admin'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)

        db = get_db()
        db.execute("UPDATE email_otp SET otp_hash = ? WHERE email = ?", (generate_password_hash('111222'), email))
        db.commit()
        db.close()

        self.client.post('/verify-otp', data={'otp': '111222'}, follow_redirects=True)

        db = get_db()
        user = db.execute("SELECT role FROM users WHERE email = ?", (email,)).fetchone()
        db.close()
        self.assertIsNotNone(user)
        self.assertEqual(user['role'], 'Student')

    def test_02_forgot_and_reset_password_anti_enumeration(self):
        """Forgot/Reset password uses OTP safely and does not reveal whether an email is registered."""
        res_unknown = self.client.post('/forgot-password', data={
            'email': 'phase5_nobody@college.com'
        }, follow_redirects=True)
        res_known = self.client.post('/forgot-password', data={
            'email': 'rahul@college.com'
        }, follow_redirects=True)

        self.assertIn(b'If an account exists for that email address', res_unknown.data)
        self.assertIn(b'If an account exists for that email address', res_known.data)

        # Verify reset OTP with known code
        db = get_db()
        pending = db.execute("SELECT * FROM email_otp WHERE email = 'rahul@college.com' AND purpose = 'reset'").fetchone()
        self.assertIsNotNone(pending)
        db.execute("UPDATE email_otp SET otp_hash = ? WHERE email = 'rahul@college.com'", (generate_password_hash('654321'),))
        db.commit()
        db.close()

        # Wrong OTP decrements attempts
        wrong = self.client.post('/reset-password', data={
            'otp': '000000',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }, follow_redirects=True)
        self.assertIn(b'4 attempt(s) remaining', wrong.data)

        # Correct OTP updates hashed password, then restore original password for other tests
        ok = self.client.post('/reset-password', data={
            'otp': '654321',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123'
        }, follow_redirects=True)
        self.assertIn(b'Your password has been reset successfully', ok.data)

        db = get_db()
        u = db.execute("SELECT password FROM users WHERE email = 'rahul@college.com'").fetchone()
        self.assertTrue(check_password_hash(u['password'], 'newpassword123'))
        db.execute("UPDATE users SET password = ? WHERE email = 'rahul@college.com'", (generate_password_hash('rahul123'),))
        db.commit()
        db.close()

    def test_03_checkout_meetup_delivery_seller_orders_and_cancellation(self):
        """Test meetup_point/delivery_note saving, seller received orders, status update, and buyer cancellation."""
        # Create a clean dedicated product listed by Rahul (user_id=2)
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (2, 1, 'Phase5 Order Flow Book', 'Order cancellation test item', 350.00, 'Like New', 'default_product.png', 'available')
        """)
        pid = cur.lastrowid
        db.commit()
        db.close()

        # Buyer Priya (user_id=3) adds Rahul's product to cart and checks out
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'}, follow_redirects=True)

        checkout_res = self.client.post('/checkout', data={
            'payment_method': 'UPI (Google Pay / PhonePe / Paytm)',
            'meetup_point': 'Hostel Gate 1',
            'delivery_note': 'Call me at 5 PM near Hostel Gate 1'
        }, follow_redirects=True)
        self.assertEqual(checkout_res.status_code, 200)
        self.assertIn(b'Hostel Gate 1', checkout_res.data)
        self.assertIn(b'Call me at 5 PM near Hostel Gate 1', checkout_res.data)
        self.assertIn(b'Simulated Demo', checkout_res.data)

        db = get_db()
        order = db.execute("SELECT * FROM orders WHERE buyer_id = 3 ORDER BY order_id DESC LIMIT 1").fetchone()
        oid = order['order_id']
        self.assertEqual(order['meetup_point'], 'Hostel Gate 1')
        self.assertEqual(order['delivery_note'], 'Call me at 5 PM near Hostel Gate 1')
        db.close()

        # Seller Rahul (user_id=2) views /seller/orders and updates status to In Progress
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        seller_res = self.client.get('/seller/orders')
        self.assertEqual(seller_res.status_code, 200)
        self.assertIn(b'Hostel Gate 1', seller_res.data)
        self.assertIn(b'Call me at 5 PM near Hostel Gate 1', seller_res.data)

        upd_res = self.client.post(f'/seller/order/{oid}/update_status', data={'status': 'In Progress'}, follow_redirects=True)
        self.assertIn(b'In Progress', upd_res.data)

        # Unrelated user Kiran (user_id=4) cannot update Rahul's order or cancel Priya's order
        self._login_session(4, 'Kiran Verma', 'kiran@college.com')
        unauth_seller = self.client.post(f'/seller/order/{oid}/update_status', data={'status': 'Delivered'}, follow_redirects=True)
        self.assertIn(b'not authorized', unauth_seller.data)
        unauth_cancel = self.client.post(f'/order/{oid}/cancel', follow_redirects=True)
        self.assertIn(b'do not have permission', unauth_cancel.data)

        # Buyer Priya cancels eligible order -> product restored to available
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        cancel_res = self.client.post(f'/order/{oid}/cancel', follow_redirects=True)
        self.assertIn(b'has been cancelled', cancel_res.data)

        db = get_db()
        cancelled_order = db.execute("SELECT status FROM orders WHERE order_id = ?", (oid,)).fetchone()
        prod = db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()
        payment = db.execute("SELECT status FROM payments WHERE order_id = ?", (oid,)).fetchone()
        self.assertEqual(cancelled_order['status'], 'Cancelled')
        self.assertEqual(prod['status'], 'available')
        self.assertEqual(payment['status'], 'Refunded')
        db.execute("DELETE FROM orders WHERE order_id = ?", (oid,))
        db.execute("DELETE FROM products WHERE product_id = ?", (pid,))
        db.commit()
        db.close()

    def test_04_prevent_buying_sold_product_and_wishlist_move_guards(self):
        """Prevent two buyers from buying the same item and guard wishlist move_to_cart."""
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (2, 2, 'Phase5 Race Test Calc', 'Sold guard test item', 650.00, 'Good', 'default_product.png', 'available')
        """)
        pid = cur.lastrowid
        db.commit()
        db.close()

        # Buyer 1 (Priya=3) and Buyer 2 (Kiran=4) both add product to cart
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

        self._login_session(4, 'Kiran Verma', 'kiran@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

        # Priya checks out first
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        res1 = self.client.post('/checkout', data={
            'payment_method': 'Cash on Campus Handover',
            'meetup_point': 'Central Library Lawn',
            'delivery_note': 'First buyer'
        }, follow_redirects=True)
        self.assertIn(b'Receipt for Order', res1.data)

        # Kiran attempts checkout -> must be rejected cleanly
        self._login_session(4, 'Kiran Verma', 'kiran@college.com')
        res2 = self.client.post('/checkout', data={
            'payment_method': 'Cash on Campus Handover',
            'meetup_point': 'Central Library Lawn',
            'delivery_note': 'Second buyer'
        }, follow_redirects=True)
        self.assertIn(b'no longer available', res2.data)

        # Also test wishlist move_to_cart rejects sold item
        self.client.post(f'/wishlist/add/{pid}', follow_redirects=True)
        db = get_db()
        w = db.execute("SELECT wishlist_id FROM wishlist WHERE user_id = 4 AND product_id = ?", (pid,)).fetchone()
        self.assertIsNotNone(w)
        db.close()

        move_res = self.client.post(f"/wishlist/move_to_cart/{w['wishlist_id']}", follow_redirects=True)
        self.assertIn(b'already sold or unavailable', move_res.data)

        # Cleanup cart, wishlist, order, and dedicated test product
        self.client.post('/cart/clear')
        self.client.post(f"/wishlist/remove/{w['wishlist_id']}")
        db = get_db()
        latest = db.execute("SELECT order_id FROM orders WHERE buyer_id = 3 ORDER BY order_id DESC LIMIT 1").fetchone()
        if latest:
            db.execute("DELETE FROM orders WHERE order_id = ?", (latest['order_id'],))
        db.execute("DELETE FROM products WHERE product_id = ?", (pid,))
        db.commit()
        db.close()

    def test_05_multiple_images_cleanup_and_zero_review_display(self):
        """Test multi-photo upload, gallery rendering, old image cleanup, and No Reviews Yet UI."""
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        res = self.client.post('/add_product', data={
            'product_name': 'Phase5 Multi Photo Kit',
            'category_id': '1',
            'price': '299.00',
            'condition': 'Good',
            'description': 'Multi image test item',
            'images': [
                (_make_png_bytes((200, 30, 30)), 'pic1.png'),
                (_make_png_bytes((30, 200, 30)), 'pic2.png'),
            ]
        }, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'No Reviews Yet', res.data)
        self.assertIn(b'productGalleryCarousel', res.data)

        db = get_db()
        prod = db.execute("SELECT * FROM products WHERE product_name = 'Phase5 Multi Photo Kit'").fetchone()
        pid = prod['product_id']
        imgs = db.execute("SELECT * FROM product_images WHERE product_id = ? ORDER BY image_id ASC", (pid,)).fetchall()
        self.assertEqual(len(imgs), 2)
        f1, f2 = imgs[0]['filename'], imgs[1]['filename']
        self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, f1)))
        self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, f2)))
        db.close()

        # Remove first image via edit_product -> f1 deleted from disk, f2 preserved
        edit_res = self.client.post(f'/product/edit/{pid}', data={
            'product_name': 'Phase5 Multi Photo Kit',
            'category_id': '1',
            'price': '299.00',
            'condition': 'Good',
            'description': 'Edited description',
            'status': 'available',
            'remove_images': [str(imgs[0]['image_id'])]
        }, follow_redirects=True)
        self.assertEqual(edit_res.status_code, 200)
        self.assertFalse(os.path.isfile(os.path.join(UPLOAD_FOLDER, f1)))
        self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, f2)))

        # Delete product -> f2 cleaned up from disk
        del_res = self.client.post(f'/product/delete/{pid}', follow_redirects=True)
        self.assertEqual(del_res.status_code, 200)
        self.assertFalse(os.path.isfile(os.path.join(UPLOAD_FOLDER, f2)))

    def test_06_chat_product_context(self):
        """Clicking Chat Seller attaches product context and renders it in messages."""
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        get_res = self.client.get('/messages?chat_with=2&product_id=1')
        self.assertEqual(get_res.status_code, 200)
        self.assertIn(b'Engineering Mathematics', get_res.data)

        post_res = self.client.post('/messages', data={
            'receiver_id': '2',
            'product_id': '1',
            'message': 'Phase5 context chat inquiry'
        }, follow_redirects=True)
        self.assertEqual(post_res.status_code, 200)
        self.assertIn(b'Re: Engineering Mathematics', post_res.data)

    def test_07_http_method_security_and_smtp_authz(self):
        """Converted state-changing routes reject GET, and /test-smtp requires Admin."""
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')

        for path in [
            '/product/delete/1',
            '/product/toggle_status/1',
            '/cart/clear',
            '/cart/remove/1',
            '/wishlist/add/1',
            '/wishlist/remove/1',
            '/wishlist/move_to_cart/1',
        ]:
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 405, f"Expected 405 for GET {path}, got {resp.status_code}")

        # Student blocked from admin actions and removed /test-smtp returns 404
        admin_student = self.client.get('/admin/users', follow_redirects=True)
        self.assertIn(b'Access denied', admin_student.data)

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        self.assertEqual(self.client.get('/admin/toggle_user/2').status_code, 405)
        self.assertEqual(self.client.get('/test-smtp').status_code, 404)

    def test_08_csrf_protection_enforced(self):
        """When CSRF is enabled, missing token returns 400 and valid token succeeds."""
        app.config['WTF_CSRF_ENABLED'] = True
        try:
            self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
            # POST without CSRF token -> 400
            bad = self.client.post('/cart/clear')
            self.assertEqual(bad.status_code, 400)
            self.assertIn(b'Security Verification Failed', bad.data)

            # Extract valid CSRF token from /profile page
            page = self.client.get('/profile')
            m = re.search(rb'name="csrf_token"\s+value="([^"]+)"', page.data)
            self.assertIsNotNone(m)
            token = m.group(1).decode('utf-8')

            good = self.client.post('/cart/clear', data={'csrf_token': token}, follow_redirects=True)
            self.assertEqual(good.status_code, 200)
            self.assertIn(b'cart has been cleared', good.data)
        finally:
            app.config['WTF_CSRF_ENABLED'] = False

    def test_09_pagination_and_error_pages(self):
        """Test pagination across /products + admin tables and custom 404/500 pages."""
        # Create 10 temporary products so /products has 2+ pages
        db = get_db()
        for i in range(10):
            db.execute("""
                INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
                VALUES (2, 1, ?, 'Pagination test item', 100.0, 'Good', 'default_product.png', 'available')
            """, (f'Phase5 Paginated Item {i}',))
        db.commit()
        db.close()

        p1 = self.client.get('/products?search=Phase5&page=1')
        p2 = self.client.get('/products?search=Phase5&page=2')
        self.assertEqual(p1.status_code, 200)
        self.assertEqual(p2.status_code, 200)
        self.assertIn(b'page=2', p1.data)
        self.assertIn(b'search=Phase5', p2.data)

        # Admin pagination endpoints
        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        self.assertEqual(self.client.get('/admin/users?page=1').status_code, 200)
        self.assertEqual(self.client.get('/admin/products?page=2').status_code, 200)
        self.assertEqual(self.client.get('/admin/orders?page=1').status_code, 200)

        # Custom 404 page
        r404 = self.client.get('/nonexistent-campus-page-xyz')
        self.assertEqual(r404.status_code, 404)
        self.assertIn(b'Page Not Found', r404.data)

        # Custom 500 error page handler (with PROPAGATE_EXCEPTIONS=False)
        from unittest.mock import patch
        prev_testing = app.config.get('TESTING')
        prev_prop = app.config.get('PROPAGATE_EXCEPTIONS')
        app.config['TESTING'] = False
        app.config['PROPAGATE_EXCEPTIONS'] = False
        try:
            with patch('app.get_db', side_effect=RuntimeError('simulated failure')):
                r500 = self.client.get('/products')
            self.assertEqual(r500.status_code, 500)
            self.assertIn(b'Something Went Wrong', r500.data)
            self.assertNotIn(b'simulated failure', r500.data)
            self.assertNotIn(b'Traceback', r500.data)
        finally:
            app.config['TESTING'] = prev_testing
            app.config['PROPAGATE_EXCEPTIONS'] = prev_prop


class TestDemoPaymentSystem(unittest.TestCase):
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
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['WTF_CSRF_ENABLED'] = False
        with self.client.session_transaction() as sess:
            sess.clear()
        self._cleanup()

    def tearDown(self):
        self._cleanup()

    def _cleanup(self):
        db = get_db()
        db.execute("DELETE FROM payments WHERE transaction_id LIKE 'TXN-CM-20%'")
        db.execute("DELETE FROM orders WHERE order_id IN (SELECT order_id FROM order_items WHERE product_id IN (SELECT product_id FROM products WHERE product_name LIKE 'DemoPay %'))")
        db.execute("DELETE FROM products WHERE product_name LIKE 'DemoPay %'")
        db.commit()
        db.close()

    def _login(self, uid, name, email, role='Student'):
        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['name'] = name
            sess['email'] = email
            sess['role'] = role
            sess['profile'] = 'default_avatar.png'

    def _create_test_product(self, name='DemoPay Textbook', price=425.00):
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (2, 1, ?, 'Demo payment test item', ?, 'Like New', 'default_product.png', 'available')
        """, (name, price))
        pid = cur.lastrowid
        db.commit()
        db.close()
        return pid

    def test_01_checkout_ui_branding_and_methods(self):
        """Checkout page uses CollegeMarket blue-and-white branding with no Razorpay references."""
        pid = self._create_test_product('DemoPay UI Book', 310.00)
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})
        res = self.client.get('/checkout')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'College', res.data)
        self.assertIn(b'Choose Payment Method', res.data)
        self.assertIn(b'Google Pay', res.data)
        self.assertIn(b'Credit / Debit Card', res.data)
        self.assertIn(b'Net Banking', res.data)
        self.assertIn(b'Wallet', res.data)
        self.assertIn(b'Pay Now', res.data)
        self.assertNotIn(b'razorpay', res.data.lower())
        self.client.post('/cart/clear')

    def test_02_all_four_demo_payment_methods_and_tx_ids(self):
        """Test UPI, Credit/Debit Card, Net Banking, and Wallet demo payments create unique TXN IDs."""
        method_payloads = [
            ('upi', {'payment_category': 'upi', 'upi_app': 'Google Pay', 'upi_id': 'priya@okaxis'}, 'UPI - Google Pay (Demo)'),
            ('card', {
                'payment_category': 'card',
                'cardholder_name': 'Priya Patel',
                'card_number': '4242 4242 4242 4242',
                'card_expiry': '12/28',
                'card_cvv': '123',
            }, 'Credit / Debit Card (Demo)'),
            ('netbanking', {'payment_category': 'netbanking', 'bank_name': 'HDFC Bank'}, 'Net Banking - HDFC Bank (Demo)'),
            ('wallet', {'payment_category': 'wallet', 'wallet_name': 'Paytm Wallet'}, 'Wallet - Paytm Wallet (Demo)'),
        ]

        seen_tx_ids = set()
        self._login(3, 'Priya Patel', 'priya@college.com')

        for idx, (label, extra_data, expected_method) in enumerate(method_payloads):
            pid = self._create_test_product(f'DemoPay Item {label}', 200.0 + idx * 50)
            self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

            # Tampered client amount must be ignored in favor of DB total
            payload = {
                'meetup_point': 'Central Library Lawn',
                'delivery_note': f'Test {label} note',
                'amount': '1.00',
                'total_amount': '1.00',
                'simulate_outcome': 'success',
                **extra_data,
            }
            res = self.client.post('/checkout', data=payload, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            self.assertIn(b'Payment Successful!', res.data)
            self.assertIn(b'Continue Shopping', res.data)
            self.assertIn(b'View Order Details', res.data)
            self.assertIn(expected_method.encode('utf-8'), res.data)
            # Ensure sensitive card data never appears in response
            self.assertNotIn(b'4242 4242 4242 4242', res.data)

            db = get_db()
            pay = db.execute("SELECT * FROM payments ORDER BY payment_id DESC LIMIT 1").fetchone()
            prod = db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()
            db.close()

            self.assertIsNotNone(pay)
            self.assertEqual(pay['status'], 'Completed')
            self.assertEqual(pay['payment_method'], expected_method)
            self.assertEqual(float(pay['amount']), 200.0 + idx * 50)
            self.assertTrue(pay['transaction_id'].startswith('TXN-CM-'))
            self.assertNotIn(pay['transaction_id'], seen_tx_ids)
            seen_tx_ids.add(pay['transaction_id'])
            self.assertEqual(prod['status'], 'sold')

    def test_03_failed_payment_and_retry_flow(self):
        """Failed demo payment records TXN ID, preserves cart & availability, and retry succeeds."""
        pid = self._create_test_product('DemoPay Retry Calculator', 550.00)
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

        fail_res = self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'PhonePe',
            'meetup_point': 'College Canteen Entrance',
            'delivery_note': 'Testing failed payment',
            'simulate_outcome': 'failed',
        }, follow_redirects=True)
        self.assertEqual(fail_res.status_code, 200)
        self.assertIn(b'Payment Failed', fail_res.data)
        self.assertIn(b'Retry Payment', fail_res.data)
        self.assertIn(b'Return to Cart', fail_res.data)

        db = get_db()
        failed_pay = db.execute("SELECT * FROM payments ORDER BY payment_id DESC LIMIT 1").fetchone()
        prod = db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()
        cart_row = db.execute("SELECT cart_id FROM cart WHERE user_id = 3").fetchone()
        cart_cnt = db.execute("SELECT COUNT(*) as c FROM cart_items WHERE cart_id = ? AND product_id = ?", (cart_row['cart_id'], pid)).fetchone()['c']
        db.close()

        self.assertEqual(failed_pay['status'], 'Failed')
        self.assertIsNone(failed_pay['order_id'])
        self.assertEqual(float(failed_pay['amount']), 550.00)
        self.assertEqual(prod['status'], 'available')
        self.assertEqual(cart_cnt, 1)

        # Retry payment -> success
        retry_res = self.client.post('/checkout', data={
            'payment_category': 'wallet',
            'wallet_name': 'Amazon Pay',
            'meetup_point': 'College Canteen Entrance',
            'delivery_note': 'Retry succeeded',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertEqual(retry_res.status_code, 200)
        self.assertIn(b'Payment Successful!', retry_res.data)

        db = get_db()
        prod_after = db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()
        cart_after = db.execute("SELECT COUNT(*) as c FROM cart_items WHERE cart_id = ? AND product_id = ?", (cart_row['cart_id'], pid)).fetchone()['c']
        db.close()
        self.assertEqual(prod_after['status'], 'sold')
        self.assertEqual(cart_after, 0)

    def test_04_unauthorized_payment_access_and_duplicate_submit_prevention(self):
        """Students cannot view other students' payments and duplicate checkout nonce is rejected."""
        pid = self._create_test_product('DemoPay Security Book', 400.00)
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

        checkout_page = self.client.get('/checkout')
        m = re.search(rb'name="checkout_nonce"\s+value="([^"]+)"', checkout_page.data)
        self.assertIsNotNone(m)
        nonce = m.group(1).decode('utf-8')

        # First submission succeeds
        ok_res = self.client.post('/checkout', data={
            'checkout_nonce': nonce,
            'payment_category': 'netbanking',
            'bank_name': 'State Bank of India (SBI)',
            'meetup_point': 'Central Library Lawn',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertIn(b'Payment Successful!', ok_res.data)

        db = get_db()
        pay = db.execute("SELECT transaction_id FROM payments ORDER BY payment_id DESC LIMIT 1").fetchone()
        tx_id = pay['transaction_id']
        db.close()

        # Replaying the exact same checkout_nonce on a new cart item must be blocked
        pid2 = self._create_test_product('DemoPay Replay Item', 150.00)
        self.client.post(f'/cart/add/{pid2}', data={'quantity': '1'})
        dup_res = self.client.post('/checkout', data={
            'checkout_nonce': nonce,
            'payment_category': 'upi',
            'upi_app': 'Paytm',
            'meetup_point': 'Central Library Lawn',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertIn(b'already submitted or expired', dup_res.data)
        self.client.post('/cart/clear')

        # Another student (Kiran, user_id=4) cannot access Priya's payment success page
        self._login(4, 'Kiran Verma', 'kiran@college.com')
        unauth = self.client.get(f'/payment/success/{tx_id}', follow_redirects=True)
        self.assertIn(b'do not have permission to view this payment record', unauth.data)

        # Unauthenticated user is redirected to login
        with self.client.session_transaction() as sess:
            sess.clear()
        anon = self.client.get(f'/payment/success/{tx_id}', follow_redirects=True)
        self.assertIn(b'Please log in to continue', anon.data)


class TestAdvancedAndAdminFeatures(unittest.TestCase):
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
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['WTF_CSRF_ENABLED'] = False
        with self.client.session_transaction() as sess:
            sess.clear()
        self._cleanup_test_data()

    def tearDown(self):
        app.config['WTF_CSRF_ENABLED'] = False
        self._cleanup_test_data()

    def _cleanup_test_data(self):
        db = get_db()
        # Restore seeded student academic columns for user 2 and user 3, active flag for seeded users
        db.execute("""
            UPDATE users
            SET department = NULL, semester = NULL, academic_year = NULL, hostel_block = NULL
            WHERE user_id IN (2, 3, 4)
        """)
        db.execute("UPDATE users SET is_active = 1 WHERE user_id IN (1, 2, 3, 4, 5)")
        db.execute("DELETE FROM product_reports WHERE description LIKE 'AdvTest%' OR reason = 'Other'")
        db.execute("DELETE FROM reviews WHERE comment LIKE 'AdvTest%'")
        db.execute("DELETE FROM messages WHERE message LIKE 'AdvTest%'")
        db.execute("DELETE FROM payments WHERE transaction_id LIKE 'TXN-ADV%' OR order_id IN (SELECT order_id FROM orders WHERE delivery_note LIKE 'AdvTest%')")
        db.execute("DELETE FROM orders WHERE delivery_note LIKE 'AdvTest%'")
        db.execute("DELETE FROM products WHERE product_name LIKE 'AdvTest%' OR product_name = '+1+1 CSV Formula Book'")
        db.execute("DELETE FROM categories WHERE category_name LIKE 'AdvTest%'")
        db.execute("DELETE FROM users WHERE email LIKE 'advtest_%@college.com'")
        db.commit()
        db.close()

    def _login_session(self, user_id, name, email, role='Student'):
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_id
            sess['name'] = name
            sess['email'] = email
            sess['role'] = role
            sess['profile'] = 'default_avatar.png'

    def _create_product(self, seller_id=2, name='AdvTest Product', price=350.0, category_id=1):
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (?, ?, ?, 'AdvTest item description', ?, 'Good', 'default_product.png', 'available')
        """, (seller_id, category_id, name, price))
        pid = cur.lastrowid
        db.commit()
        db.close()
        return pid

    def test_01_student_profile_academic_information(self):
        """Students can update and view academic details while invalid input is rejected."""
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        res = self.client.post('/profile', data={
            'action': 'update_profile',
            'name': 'Rahul Sharma',
            'phone': '9876543210',
            'department': 'Computer Science',
            'semester': 'Semester 6',
            'academic_year': '3rd Year',
            'hostel_block': 'Hostel Block B',
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Profile updated successfully', res.data)
        self.assertIn(b'Computer Science', res.data)
        self.assertIn(b'Semester 6', res.data)
        self.assertIn(b'Hostel Block B', res.data)

        # Invalid semester (>12) and script characters must be rejected
        bad_sem = self.client.post('/profile', data={
            'action': 'update_profile',
            'name': 'Rahul Sharma',
            'phone': '9876543210',
            'department': 'Computer Science',
            'semester': '99',
            'academic_year': '3rd Year',
            'hostel_block': 'Block B',
        }, follow_redirects=True)
        self.assertIn(b'Semester number must be between 1 and 12', bad_sem.data)

        bad_xss = self.client.post('/profile', data={
            'action': 'update_profile',
            'name': 'Rahul Sharma',
            'department': '<script>alert(1)</script>',
        }, follow_redirects=True)
        self.assertIn(b'contains invalid characters', bad_xss.data)

    def test_02_printable_order_receipt_and_access_control(self):
        """Order detail renders A4 print receipt for owner & admin, and blocks other students."""
        pid = self._create_product(seller_id=2, name='AdvTest Receipt Item', price=425.0)
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})
        self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'Google Pay',
            'meetup_point': 'Central Library Lawn',
            'delivery_note': 'AdvTest Receipt Meetup Note',
            'simulate_outcome': 'success',
        }, follow_redirects=True)

        db = get_db()
        order = db.execute("SELECT order_id FROM orders WHERE delivery_note = 'AdvTest Receipt Meetup Note'").fetchone()
        db.close()
        self.assertIsNotNone(order)
        oid = order['order_id']

        owner_res = self.client.get(f'/order/{oid}')
        self.assertEqual(owner_res.status_code, 200)
        self.assertIn(b'@media print', owner_res.data)
        self.assertIn(b'window.print()', owner_res.data)
        self.assertIn(b'CollegeMarket Official Receipt', owner_res.data)
        self.assertIn(b'AdvTest Receipt Item', owner_res.data)
        self.assertIn(b'Central Library Lawn', owner_res.data)

        # Admin can view receipt
        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        admin_res = self.client.get(f'/order/{oid}')
        self.assertEqual(admin_res.status_code, 200)
        self.assertIn(b'AdvTest Receipt Item', admin_res.data)

        # Another student (Kiran, id=4) cannot view Priya's receipt
        self._login_session(4, 'Kiran Verma', 'kiran@college.com')
        other_res = self.client.get(f'/order/{oid}', follow_redirects=True)
        self.assertIn(b'do not have permission to view this order', other_res.data)

    def test_03_live_chat_polling_and_unread_sync(self):
        """JSON /messages/poll returns only conversation messages after after_id and clears unread."""
        db = get_db()
        cur1 = db.execute(
            "INSERT INTO messages (sender_id, receiver_id, message, status) VALUES (3, 2, 'AdvTest Ping 1', 'unread')"
        )
        msg1_id = cur1.lastrowid
        cur2 = db.execute(
            "INSERT INTO messages (sender_id, receiver_id, message, status) VALUES (3, 2, 'AdvTest Ping 2', 'unread')"
        )
        msg2_id = cur2.lastrowid
        # Private message between users 3 and 4 must never leak to user 2
        db.execute(
            "INSERT INTO messages (sender_id, receiver_id, message, status) VALUES (3, 4, 'AdvTest Private 3to4', 'unread')"
        )
        db.commit()
        db.close()

        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        res = self.client.get(f'/messages/poll?chat_with=3&after_id={msg1_id - 1}')
        self.assertEqual(res.status_code, 200)
        payload = res.get_json()
        self.assertTrue(payload['ok'])
        texts = [m['message'] for m in payload['messages']]
        self.assertIn('AdvTest Ping 1', texts)
        self.assertIn('AdvTest Ping 2', texts)
        self.assertNotIn('AdvTest Private 3to4', texts)

        # Polling again with after_id=msg2_id returns zero duplicates, and unread count for chat 3 is 0
        res2 = self.client.get(f'/messages/poll?chat_with=3&after_id={msg2_id}')
        payload2 = res2.get_json()
        self.assertEqual(payload2['messages'], [])
        self.assertEqual(payload2['unread_by_user'].get('3', 0), 0)

    def test_04_product_reporting_and_admin_report_management(self):
        """Students report suspicious products once; admins moderate or delete the listing."""
        pid = self._create_product(seller_id=2, name='AdvTest Suspicious Laptop', price=1200.0)

        # Seller cannot report own listing
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        own_res = self.client.post(f'/product/{pid}/report', data={
            'reason': 'Fake or Counterfeit Product',
            'description': 'AdvTest self report',
        }, follow_redirects=True)
        self.assertIn(b'cannot report your own product', own_res.data)

        # Buyer/Student (Priya) reports product
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        ok_rep = self.client.post(f'/product/{pid}/report', data={
            'reason': 'Fake or Counterfeit Product',
            'description': 'AdvTest suspicious stock photos',
        }, follow_redirects=True)
        self.assertIn(b'report has been submitted', ok_rep.data)

        # Duplicate active report is blocked
        dup_rep = self.client.post(f'/product/{pid}/report', data={
            'reason': 'Spam or Duplicate Listing',
            'description': 'AdvTest duplicate',
        }, follow_redirects=True)
        self.assertIn(b'already submitted an active report', dup_rep.data)

        db = get_db()
        rep = db.execute("SELECT report_id FROM product_reports WHERE product_id = ? AND reporter_id = 3", (pid,)).fetchone()
        db.close()
        self.assertIsNotNone(rep)
        rid = rep['report_id']

        # Student blocked from admin reports
        self.assertIn(b'Access denied', self.client.get('/admin/reports', follow_redirects=True).data)

        # Admin reviews and updates report status + note
        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        rep_page = self.client.get('/admin/reports')
        self.assertEqual(rep_page.status_code, 200)
        self.assertIn(b'AdvTest Suspicious Laptop', rep_page.data)

        upd_res = self.client.post(f'/admin/report/update/{rid}', data={
            'status': 'Reviewed',
            'admin_action': 'Warned seller to upload real photo',
        }, follow_redirects=True)
        self.assertIn(b'updated to Reviewed', upd_res.data)

        # Admin removes violating product listing via report action
        rem_res = self.client.post(f'/admin/report/update/{rid}', data={
            'remove_product': '1',
        }, follow_redirects=True)
        self.assertIn(b'was removed', rem_res.data)

        db = get_db()
        gone = db.execute("SELECT product_id FROM products WHERE product_id = ?", (pid,)).fetchone()
        db.close()
        self.assertIsNone(gone)

    def test_05_admin_payment_logs_and_orders_search_filter(self):
        """Admin payment logs include failed attempts; admin orders filter by search/status and show meetup."""
        pid = self._create_product(seller_id=2, name='AdvTest Calc Item', price=550.0)
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})

        # Failed payment attempt first
        self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'PhonePe',
            'meetup_point': 'Hostel Gate 1',
            'delivery_note': 'AdvTest Order Filter Item',
            'simulate_outcome': 'failed',
        }, follow_redirects=True)

        # Successful payment second
        self.client.post('/checkout', data={
            'payment_category': 'wallet',
            'wallet_name': 'Paytm Wallet',
            'meetup_point': 'Hostel Gate 1',
            'delivery_note': 'AdvTest Order Filter Item',
            'simulate_outcome': 'success',
        }, follow_redirects=True)

        # Non-admin denied
        self.assertIn(b'Access denied', self.client.get('/admin/payments', follow_redirects=True).data)

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        pay_failed = self.client.get('/admin/payments?status=Failed&search=priya@college.com')
        self.assertEqual(pay_failed.status_code, 200)
        self.assertIn(b'No Order Created', pay_failed.data)
        self.assertIn(b'Failed', pay_failed.data)

        ord_res = self.client.get('/admin/orders?status=Confirmed&search=priya@college.com')
        self.assertEqual(ord_res.status_code, 200)
        self.assertIn(b'AdvTest Calc Item', ord_res.data)
        self.assertIn(b'Hostel Gate 1', ord_res.data)

    def test_06_admin_review_moderation(self):
        """Admin can filter and delete inappropriate reviews without deleting product or user."""
        pid = self._create_product(seller_id=2, name='AdvTest Reviewed Item', price=300.0)
        db = get_db()
        cur = db.execute(
            "INSERT INTO reviews (user_id, product_id, rating, comment) VALUES (3, ?, 1, 'AdvTest spam link review')",
            (pid,)
        )
        rev_id = cur.lastrowid
        db.commit()
        db.close()

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        rev_page = self.client.get('/admin/reviews?rating=1&search=AdvTest')
        self.assertEqual(rev_page.status_code, 200)
        self.assertIn(b'AdvTest spam link review', rev_page.data)

        del_res = self.client.post(f'/admin/review/delete/{rev_id}', follow_redirects=True)
        self.assertIn(b'has been deleted', del_res.data)

        db = get_db()
        rev_gone = db.execute("SELECT review_id FROM reviews WHERE review_id = ?", (rev_id,)).fetchone()
        prod_still = db.execute("SELECT product_id FROM products WHERE product_id = ?", (pid,)).fetchone()
        user_still = db.execute("SELECT user_id FROM users WHERE user_id = 3").fetchone()
        db.close()
        self.assertIsNone(rev_gone)
        self.assertIsNotNone(prod_still)
        self.assertIsNotNone(user_still)

    def test_07_admin_category_edit_preserves_products(self):
        """Admin can edit category name/description while preserving category_id and linked products."""
        db = get_db()
        cur = db.execute("INSERT INTO categories (category_name, description) VALUES ('AdvTest OldCat', 'Old desc')")
        cid = cur.lastrowid
        db.commit()
        db.close()

        pid = self._create_product(seller_id=2, name='AdvTest Categorized Item', price=200.0, category_id=cid)

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        ok_edit = self.client.post('/admin/categories', data={
            'action': 'edit',
            'category_id': str(cid),
            'category_name': 'AdvTest NewCat',
            'description': 'Updated campus desc',
        }, follow_redirects=True)
        self.assertIn(b'updated successfully', ok_edit.data)
        self.assertIn(b'AdvTest NewCat', ok_edit.data)

        # Duplicate name edit rejected
        dup_edit = self.client.post('/admin/categories', data={
            'action': 'edit',
            'category_id': str(cid),
            'category_name': 'Books & Study Material',
            'description': 'Dup test',
        }, follow_redirects=True)
        self.assertIn(b'already exists', dup_edit.data)

        # Linked product still points to same category_id
        db = get_db()
        prod = db.execute("SELECT category_id FROM products WHERE product_id = ?", (pid,)).fetchone()
        db.close()
        self.assertEqual(prod['category_id'], cid)

    def test_08_immediate_logout_after_user_deactivation(self):
        """Deactivated student is immediately logged out on their next protected or polling request."""
        db = get_db()
        cur = db.execute("""
            INSERT INTO users (name, email, password, role, is_active, is_verified)
            VALUES ('AdvTest Student', 'advtest_deact@college.com', ?, 'Student', 1, 1)
        """, (generate_password_hash('secret123'),))
        uid = cur.lastrowid
        db.commit()
        db.close()

        # Simulate active logged-in session for this student
        student_client = app.test_client()
        with student_client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['name'] = 'AdvTest Student'
            sess['email'] = 'advtest_deact@college.com'
            sess['role'] = 'Student'
            sess['profile'] = 'default_avatar.png'

        # Works while active
        self.assertEqual(student_client.get('/dashboard').status_code, 200)

        # Admin deactivates user
        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        t_res = self.client.post(f'/admin/toggle_user/{uid}', follow_redirects=True)
        self.assertIn(b'User status updated successfully', t_res.data)

        # Student's very next request to /dashboard is immediately rejected and redirected to login
        dash_after = student_client.get('/dashboard', follow_redirects=True)
        self.assertIn(b'account has been deactivated', dash_after.data)
        self.assertIn(b'Sign in to your CollegeMarket student account', dash_after.data)

        # Session was cleared
        with student_client.session_transaction() as sess:
            self.assertNotIn('user_id', sess)

    def test_09_admin_dashboard_charts_and_csv_formula_safety(self):
        """Admin dashboard exposes charts + SMTP link; CSV export blocks spreadsheet formula injection."""
        # Create an order whose delivery note & buyer name start with formula characters
        db = get_db()
        cur_u = db.execute("""
            INSERT INTO users (name, email, password, role, is_active, is_verified)
            VALUES ('=HYPERLINK("http://evil","Click")', 'advtest_csv@college.com', ?, 'Student', 1, 1)
        """, (generate_password_hash('secret123'),))
        bad_uid = cur_u.lastrowid
        db.commit()
        db.close()

        pid = self._create_product(seller_id=2, name='+1+1 CSV Formula Book', price=199.0)
        db = get_db()
        cur_o = db.execute("""
            INSERT INTO orders (buyer_id, total_amount, status, meetup_point, delivery_note)
            VALUES (?, 199.0, 'Confirmed', 'Central Library Lawn', 'AdvTest @SUM(A1:A2)')
        """, (bad_uid,))
        oid = cur_o.lastrowid
        db.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase) VALUES (?, ?, 1, 199.0)",
            (oid, pid)
        )
        db.execute("""
            INSERT INTO payments (order_id, user_id, amount, payment_method, payment_mode, transaction_id, status)
            VALUES (?, ?, 199.0, 'UPI - Google Pay', 'Simulated Demo', 'TXN-ADV-CSV001', 'Completed')
        """, (oid, bad_uid))
        db.commit()
        db.close()

        # Student denied CSV export
        self._login_session(2, 'Rahul Sharma', 'rahul@college.com')
        self.assertIn(b'Access denied', self.client.get('/admin/export/orders-csv', follow_redirects=True).data)

        # Admin sees dashboard charts and sanitized CSV
        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        dash = self.client.get('/admin')
        self.assertEqual(dash.status_code, 200)
        self.assertIn(b'categoryChart', dash.data)
        self.assertIn(b'ordersChart', dash.data)
        self.assertIn(b'paymentsChart', dash.data)
        self.assertNotIn(b'/test-smtp', dash.data)

        csv_res = self.client.get('/admin/export/orders-csv')
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn('text/csv', csv_res.content_type)
        csv_text = csv_res.data.decode('utf-8')
        self.assertIn("'=HYPERLINK(", csv_text)
        self.assertIn("'+1+1 CSV Formula Book (x1)", csv_text)
        self.assertIn('TXN-ADV-CSV001', csv_text)

    def test_10_csrf_and_method_protection_on_new_endpoints(self):
        """New mutating endpoints reject GET (405) and enforce CSRF tokens when enabled."""
        pid = self._create_product(seller_id=2, name='AdvTest CSRF Item', price=120.0)
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        self.assertEqual(self.client.get(f'/product/{pid}/report').status_code, 405)

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        self.assertEqual(self.client.get('/admin/review/delete/99999').status_code, 405)
        self.assertEqual(self.client.get('/admin/report/update/99999').status_code, 405)

        app.config['WTF_CSRF_ENABLED'] = True
        try:
            self._login_session(3, 'Priya Patel', 'priya@college.com')
            bad_post = self.client.post(f'/product/{pid}/report', data={'reason': 'Other', 'description': 'AdvTest'})
            self.assertEqual(bad_post.status_code, 400)
        finally:
            app.config['WTF_CSRF_ENABLED'] = False

        # Every HTML <form method="POST"> must include csrf_token
        import pathlib
        tpl_root = pathlib.Path(app.root_path) / 'templates'
        missing_csrf = []
        for path in tpl_root.rglob('*.html'):
            txt = path.read_text(encoding='utf-8')
            for m in re.finditer(r'(?is)<form\b[^>]*method=["\']POST["\'][^>]*>(.*?)</form>', txt):
                if 'csrf_token' not in m.group(1):
                    missing_csrf.append(str(path.relative_to(app.root_path)))
        self.assertEqual(missing_csrf, [])

        # Verify student pages remain untouched while all Admin routes render the redesigned sidebar
        self._login_session(3, 'Priya Patel', 'priya@college.com')
        stu_home = self.client.get('/')
        self.assertIn(b'dropdown-menu', stu_home.data)
        self.assertIn(b'My Dashboard', stu_home.data)
        self.assertIn(b'Seller Received Orders', stu_home.data)
        self.assertIn(b'My Orders', stu_home.data)
        self.assertNotIn(b'cmAdminSidebar', stu_home.data)
        self.assertNotIn(b'cm-admin-layout', stu_home.data)

        self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
        adm_home = self.client.get('/')
        self.assertIn(b'Open Admin Panel', adm_home.data)
        self.assertIn(b'Profile Settings', adm_home.data)
        self.assertNotIn(b'My Dashboard', adm_home.data)
        self.assertNotIn(b'Seller Received Orders', adm_home.data)
        self.assertNotIn(b'My Orders', adm_home.data)

        admin_routes = [
            '/admin',
            '/admin/users',
            '/admin/products',
            '/admin/categories',
            '/admin/orders',
            '/admin/payments',
            '/admin/reviews',
            '/admin/reports',
        ]
        for route in admin_routes:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, f"Failed GET {route}")
            self.assertIn(b'id="cmAdminSidebar"', resp.data)
            self.assertIn(b'cm-admin-profile', resp.data)
            self.assertIn(b'Administrator', resp.data)
            self.assertIn(b'cm-admin-link is-active', resp.data)
            self.assertIn(b'/admin/export/orders-csv', resp.data)
            self.assertNotIn(b'SMTP Diagnostics', resp.data)
            self.assertIn(b'id="cmAdminMenuToggle"', resp.data)
            self.assertIn(b'id="cmAdminCollapseBtn"', resp.data)
            self.assertIn(b'href="/logout"', resp.data)

    def test_11_admin_profile_excludes_academic_fields_and_preserves_updates(self):
        """Admin Profile Settings omits Academic Information while retaining personal/photo/password updates."""
        db = get_db()
        orig_admin = db.execute(
            "SELECT name, phone, profile, password FROM users WHERE user_id = 1"
        ).fetchone()
        cols = {row[1] for row in db.execute("PRAGMA table_info(users)").fetchall()}
        db.close()

        # Database academic columns remain preserved for Student profiles
        self.assertTrue({'department', 'semester', 'academic_year', 'hostel_block'}.issubset(cols))

        uploaded_avatar = None
        try:
            self._login_session(1, 'Admin User', 'admin@college.com', role='Admin')
            page = self.client.get('/profile')
            self.assertEqual(page.status_code, 200)

            # Academic section & fields must NOT appear on Admin Profile Settings
            self.assertNotIn(b'Academic Information', page.data)
            self.assertNotIn(b'name="department"', page.data)
            self.assertNotIn(b'name="semester"', page.data)
            self.assertNotIn(b'name="academic_year"', page.data)
            self.assertNotIn(b'name="hostel_block"', page.data)
            self.assertNotIn(b'Hostel / Block:', page.data)

            # Core Admin profile fields remain intact
            self.assertIn(b'Administrator', page.data)
            self.assertIn(b'name="name"', page.data)
            self.assertIn(b'name="phone"', page.data)
            self.assertIn(b'name="profile_image"', page.data)
            self.assertIn(b'readonly', page.data)
            self.assertIn(b'Change Password', page.data)

            # Update Full Name, Contact Phone, and Profile Photo; stray academic fields must be ignored
            upd = self.client.post('/profile', data={
                'action': 'update_profile',
                'name': 'Campus Chief Admin',
                'phone': '9123456789',
                'department': 'Should Be Ignored',
                'semester': 'Semester 8',
                'profile_image': (_make_png_bytes(), 'admin_avatar.png'),
            }, content_type='multipart/form-data', follow_redirects=True)
            self.assertEqual(upd.status_code, 200)
            self.assertIn(b'Profile updated successfully', upd.data)
            self.assertIn(b'Campus Chief Admin', upd.data)

            db = get_db()
            adm_after = db.execute(
                "SELECT name, phone, profile, department, semester FROM users WHERE user_id = 1"
            ).fetchone()
            db.close()
            self.assertEqual(adm_after['name'], 'Campus Chief Admin')
            self.assertEqual(adm_after['phone'], '9123456789')
            self.assertTrue(adm_after['profile'].startswith('avatar_'))
            self.assertIsNone(adm_after['department'])
            self.assertIsNone(adm_after['semester'])
            uploaded_avatar = adm_after['profile']

            # Direct change_password without OTP verification must be rejected
            unverified_res = self.client.post('/profile', data={
                'action': 'change_password',
                'current_password': 'admin123',
                'new_password': 'adminNew456',
                'confirm_password': 'adminNew456',
            }, follow_redirects=True)
            self.assertIn(b'Please verify your email OTP before changing your password', unverified_res.data)

            db = get_db()
            unchanged_hash = db.execute("SELECT password FROM users WHERE user_id = 1").fetchone()['password']
            db.close()
            self.assertTrue(check_password_hash(unchanged_hash, 'admin123'))

            # Change Password works cleanly once OTP is verified
            send_otp_res = self.client.post('/profile', data={
                'action': 'send_password_otp',
                'current_password': 'admin123',
            }, follow_redirects=True)
            self.assertIn(b'6-digit verification OTP has been sent', send_otp_res.data)

            db = get_db()
            db.execute(
                "UPDATE email_otp SET otp_hash = ? WHERE email = 'admin@college.com' AND purpose = 'password_change'",
                (generate_password_hash('654321'),),
            )
            db.commit()
            db.close()

            verify_otp_res = self.client.post('/profile', data={
                'action': 'verify_password_otp',
                'otp': '654321',
            }, follow_redirects=True)
            self.assertIn(b'OTP verified!', verify_otp_res.data)

            pwd_ok = self.client.post('/profile', data={
                'action': 'change_password',
                'current_password': 'admin123',
                'new_password': 'adminNew456',
                'confirm_password': 'adminNew456',
            }, follow_redirects=True)
            self.assertIn(b'Password changed successfully.', pwd_ok.data)

            db = get_db()
            new_hash = db.execute("SELECT password FROM users WHERE user_id = 1").fetchone()['password']
            db.close()
            self.assertTrue(check_password_hash(new_hash, 'adminNew456'))
        finally:
            db = get_db()
            db.execute("""
                UPDATE users
                SET name = ?, phone = ?, profile = ?, password = ?,
                    department = NULL, semester = NULL, academic_year = NULL, hostel_block = NULL
                WHERE user_id = 1
            """, (orig_admin['name'], orig_admin['phone'], orig_admin['profile'], orig_admin['password']))
            db.commit()
            db.close()
            if uploaded_avatar and uploaded_avatar != orig_admin['profile']:
                avatar_path = os.path.join(UPLOAD_FOLDER, os.path.basename(uploaded_avatar))
                if os.path.isfile(avatar_path):
                    os.remove(avatar_path)


class TestAdminContentManagement(unittest.TestCase):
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
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['WTF_CSRF_ENABLED'] = False
        with self.client.session_transaction() as sess:
            sess.clear()
        self._cleanup()

    def tearDown(self):
        app.config['WTF_CSRF_ENABLED'] = False
        self._cleanup()

    def _cleanup(self):
        db = get_db()
        # Clean up any uploaded images attached to temporary CMS records before deleting rows
        for row in db.execute("SELECT image FROM categories WHERE category_name LIKE 'CMSTest%'").fetchall():
            if row['image'] and row['image'] not in ('default_product.png', 'default_avatar.png'):
                p = os.path.join(UPLOAD_FOLDER, os.path.basename(row['image']))
                if os.path.isfile(p):
                    os.remove(p)
        for row in db.execute("SELECT image FROM announcements WHERE title LIKE 'CMSTest%'").fetchall():
            if row['image']:
                p = os.path.join(UPLOAD_FOLDER, os.path.basename(row['image']))
                if os.path.isfile(p):
                    os.remove(p)
        for row in db.execute("SELECT image FROM homepage_banners WHERE title LIKE 'CMSTest%'").fetchall():
            if row['image']:
                p = os.path.join(UPLOAD_FOLDER, os.path.basename(row['image']))
                if os.path.isfile(p):
                    os.remove(p)
        for row in db.execute("""
            SELECT filename FROM product_images
            WHERE product_id IN (SELECT product_id FROM products WHERE product_name LIKE 'CMSTest%')
        """).fetchall():
            if row['filename'] and row['filename'] not in ('default_product.png', 'default_avatar.png'):
                p = os.path.join(UPLOAD_FOLDER, os.path.basename(row['filename']))
                if os.path.isfile(p):
                    os.remove(p)

        db.execute("DELETE FROM payments WHERE order_id IN (SELECT order_id FROM orders WHERE delivery_note LIKE 'CMSTest%')")
        db.execute("DELETE FROM orders WHERE delivery_note LIKE 'CMSTest%'")
        db.execute("DELETE FROM products WHERE product_name LIKE 'CMSTest%'")
        db.execute("DELETE FROM categories WHERE category_name LIKE 'CMSTest%'")
        db.execute("DELETE FROM announcements WHERE title LIKE 'CMSTest%'")
        db.execute("DELETE FROM offers WHERE title LIKE 'CMSTest%'")
        db.execute("DELETE FROM homepage_banners WHERE title LIKE 'CMSTest%'")
        db.execute("DELETE FROM meetup_locations WHERE location_name LIKE 'CMSTest%'")
        db.commit()
        db.close()

    def _login(self, user_id, name, email, role='Student'):
        with self.client.session_transaction() as sess:
            sess['user_id'] = user_id
            sess['name'] = name
            sess['email'] = email
            sess['role'] = role
            sess['profile'] = 'default_avatar.png'

    def test_01_admin_official_product_crud_and_distinction(self):
        """Admin can add/edit/feature/delete official CollegeMarket products distinct from student listings."""
        # Student cannot access Admin product management
        self._login(2, 'Rahul Sharma', 'rahul@college.com')
        self.assertIn(b'Access denied', self.client.get('/admin/product/add', follow_redirects=True).data)

        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        add_res = self.client.post('/admin/product/add', data={
            'product_name': 'CMSTest Official Lab Coat',
            'category_id': '4',
            'price': '550',
            'condition': 'New',
            'stock_quantity': '25',
            'status': 'available',
            'is_featured': '1',
            'description': 'Official CollegeMarket branded engineering lab coat.',
            'images': (_make_png_bytes((37, 99, 235)), 'official_coat.png'),
        }, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(add_res.status_code, 200)
        self.assertIn(b'Official CollegeMarket product', add_res.data)
        self.assertIn(b'CMSTest Official Lab Coat', add_res.data)

        db = get_db()
        prod = db.execute("SELECT * FROM products WHERE product_name = 'CMSTest Official Lab Coat'").fetchone()
        db.close()
        self.assertIsNotNone(prod)
        self.assertEqual(prod['is_official'], 1)
        self.assertEqual(prod['is_featured'], 1)
        self.assertEqual(prod['stock_quantity'], 25)
        pid = prod['product_id']
        uploaded_img = prod['image']
        self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, uploaded_img)))

        # Official badge appears on homepage, /products?seller_type=official, and product detail
        home = self.client.get('/')
        self.assertIn(b'CMSTest Official Lab Coat', home.data)
        self.assertIn(b'Official CollegeMarket', home.data)

        prods_off = self.client.get('/products?seller_type=official')
        self.assertIn(b'CMSTest Official Lab Coat', prods_off.data)
        prods_stu = self.client.get('/products?seller_type=student')
        self.assertNotIn(b'CMSTest Official Lab Coat', prods_stu.data)

        detail = self.client.get(f'/product/{pid}')
        self.assertIn(b'CollegeMarket Official Store', detail.data)

        # Edit official product & toggle featured
        edit_res = self.client.post(f'/admin/product/edit/{pid}', data={
            'product_name': 'CMSTest Official Lab Coat Pro',
            'category_id': '4',
            'price': '599',
            'condition': 'New',
            'stock_quantity': '30',
            'status': 'available',
            'is_featured': '1',
            'description': 'Updated official spec.',
        }, follow_redirects=True)
        self.assertIn(b'CMSTest Official Lab Coat Pro', edit_res.data)

        self.client.post(f'/admin/product/toggle-featured/{pid}', follow_redirects=True)
        db = get_db()
        toggled = db.execute("SELECT is_featured FROM products WHERE product_id = ?", (pid,)).fetchone()
        db.close()
        self.assertEqual(toggled['is_featured'], 0)

        # Delete cleans up DB and image file
        del_res = self.client.post(f'/admin/product/delete/{pid}', follow_redirects=True)
        self.assertIn(b'Product deleted successfully', del_res.data)
        self.assertFalse(os.path.isfile(os.path.join(UPLOAD_FOLDER, uploaded_img)))

    def test_02_category_icon_image_active_toggle_and_safe_delete(self):
        """Admin manages category icon/image/active state; inactive categories hide from storefront safely."""
        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        add_cat = self.client.post('/admin/categories', data={
            'action': 'add',
            'category_name': 'CMSTest Furniture',
            'description': 'Hostel study desks & chairs',
            'icon': 'fas fa-couch',
            'is_active': '1',
            'image': (_make_png_bytes((16, 185, 129)), 'cat_furniture.png'),
        }, content_type='multipart/form-data', follow_redirects=True)
        self.assertIn(b'CMSTest Furniture', add_cat.data)

        db = get_db()
        cat = db.execute("SELECT * FROM categories WHERE category_name = 'CMSTest Furniture'").fetchone()
        db.close()
        self.assertIsNotNone(cat)
        cid = cat['category_id']
        cat_img = cat['image']

        # Appears on homepage when active
        self.assertIn(b'CMSTest Furniture', self.client.get('/').data)

        # Create a product under this category -> cannot delete while linked
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, status)
            VALUES (2, ?, 'CMSTest Study Chair', 'Chair', 300.0, 'Good', 'available')
        """, (cid,))
        chair_pid = cur.lastrowid
        db.commit()
        db.close()

        blocked_del = self.client.post('/admin/categories', data={'action': 'delete', 'category_id': str(cid)}, follow_redirects=True)
        self.assertIn(b'Cannot delete category', blocked_del.data)

        # Deactivate category -> hidden from Browse by Category & /add_product dropdown, yet linked product detail still loads!
        self.client.post('/admin/categories', data={'action': 'toggle_status', 'category_id': str(cid)}, follow_redirects=True)
        home_html = self.client.get('/').data.decode('utf-8')
        cat_section = home_html.split('Browse by Category')[1].split('Fresh Campus Listings')[0]
        self.assertNotIn('CMSTest Furniture', cat_section)
        self.assertNotIn(b'CMSTest Furniture', self.client.get('/add_product').data)
        self.assertEqual(self.client.get(f'/product/{chair_pid}').status_code, 200)

        # Unlink product then safely delete category -> image file removed too
        db = get_db()
        db.execute("DELETE FROM products WHERE product_id = ?", (chair_pid,))
        db.commit()
        db.close()
        ok_del = self.client.post('/admin/categories', data={'action': 'delete', 'category_id': str(cid)}, follow_redirects=True)
        self.assertIn(b'Category deleted', ok_del.data)
        self.assertFalse(os.path.isfile(os.path.join(UPLOAD_FOLDER, cat_img)))

    def test_03_announcements_offers_banners_and_homepage_visibility(self):
        """Published/active CMS items show on homepage; unpublished/disabled/expired stay hidden; unsafe URLs rejected."""
        self._login(2, 'Rahul Sharma', 'rahul@college.com')
        self.assertIn(b'Access denied', self.client.get('/admin/offers-announcements', follow_redirects=True).data)
        self.assertIn(b'Access denied', self.client.get('/admin/banners', follow_redirects=True).data)

        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        today = datetime.now().strftime('%Y-%m-%d')
        future = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
        past = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')

        # 1. Announcements: published visible vs unpublished & date-validation guard
        bad_ann = self.client.post('/admin/announcement/save', data={
            'title': 'CMSTest Bad Dates',
            'start_date': future,
            'end_date': today,
            'is_published': '1',
        }, follow_redirects=True)
        self.assertIn(b'start date cannot be after end date', bad_ann.data)

        self.client.post('/admin/announcement/save', data={
            'title': 'CMSTest Live Announcement',
            'description': 'Book exchange starts this Monday!',
            'start_date': today,
            'end_date': future,
            'is_published': '1',
            'image': (_make_png_bytes((245, 158, 11)), 'ann.png'),
        }, content_type='multipart/form-data', follow_redirects=True)
        self.client.post('/admin/announcement/save', data={
            'title': 'CMSTest Draft Announcement',
            'description': 'Should stay hidden',
            'is_published': '0',
        }, follow_redirects=True)

        # 2. Offers: active vs expired
        self.client.post('/admin/offer/save', data={
            'title': 'CMSTest Active Student Offer',
            'description': 'Save on campus stationery bundles',
            'discount_type': 'percentage',
            'discount_value': '15',
            'start_date': today,
            'expiry_date': future,
            'is_active': '1',
        }, follow_redirects=True)
        self.client.post('/admin/offer/save', data={
            'title': 'CMSTest Expired Offer',
            'description': 'Old deal',
            'discount_type': 'fixed',
            'discount_value': '50',
            'start_date': past,
            'expiry_date': past,
            'is_active': '1',
        }, follow_redirects=True)

        # 3. Banners: unsafe javascript: link rejected; valid active banner shown; disabled hidden
        unsafe_ban = self.client.post('/admin/banner/save', data={
            'title': 'CMSTest XSS Banner',
            'button_text': 'Click',
            'button_link': 'javascript:alert(1)',
            'is_active': '1',
        }, follow_redirects=True)
        self.assertIn(b'valid internal path', unsafe_ban.data)

        self.client.post('/admin/banner/save', data={
            'title': 'CMSTest Live Campus Banner',
            'subtitle': 'Zero-commission student deals',
            'button_text': 'Explore Now',
            'button_link': '/products',
            'display_order': '1',
            'start_date': today,
            'end_date': future,
            'is_active': '1',
            'image': (_make_png_bytes((79, 70, 229)), 'banner.png'),
        }, content_type='multipart/form-data', follow_redirects=True)
        self.client.post('/admin/banner/save', data={
            'title': 'CMSTest Disabled Banner',
            'subtitle': 'Hidden',
            'is_active': '0',
        }, follow_redirects=True)

        # Verify homepage visibility
        home = self.client.get('/')
        self.assertEqual(home.status_code, 200)
        self.assertIn(b'CMSTest Live Announcement', home.data)
        self.assertNotIn(b'CMSTest Draft Announcement', home.data)
        self.assertIn(b'CMSTest Active Student Offer', home.data)
        self.assertIn(b'15% OFF', home.data)
        self.assertNotIn(b'CMSTest Expired Offer', home.data)
        self.assertIn(b'CMSTest Live Campus Banner', home.data)
        self.assertNotIn(b'CMSTest Disabled Banner', home.data)

    def test_04_meetup_locations_checkout_integration_and_history_preservation(self):
        """Active meetup locations populate checkout; inactive are blocked while historical orders stay intact."""
        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        add_loc = self.client.post('/admin/meetup-location/save', data={
            'location_name': 'CMSTest Student Activity Center',
            'campus_building': 'SAC Ground Floor',
            'description': 'Beside main auditorium lobby',
            'is_active': '1',
        }, follow_redirects=True)
        self.assertIn(b'CMSTest Student Activity Center', add_loc.data)

        db = get_db()
        loc = db.execute("SELECT location_id FROM meetup_locations WHERE location_name = 'CMSTest Student Activity Center'").fetchone()
        cur_p = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, status)
            VALUES (2, 1, 'CMSTest Meetup Book', 'Book', 250.0, 'Good', 'available')
        """)
        pid = cur_p.lastrowid
        cur_p2 = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, status)
            VALUES (2, 1, 'CMSTest Meetup Book 2', 'Book 2', 260.0, 'Good', 'available')
        """)
        pid2 = cur_p2.lastrowid
        db.commit()
        db.close()

        # Student sees new location at /checkout and completes order
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})
        chk_page = self.client.get('/checkout')
        self.assertIn(b'CMSTest Student Activity Center', chk_page.data)

        pay_res = self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'Google Pay',
            'meetup_point': 'CMSTest Student Activity Center',
            'delivery_note': 'CMSTest Order Note',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertIn(b'Payment Successful!', pay_res.data)

        # Admin deactivates that meetup location -> checkout rejects it for new orders,
        # while the historical order still preserves its meetup_point!
        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        self.client.post(f"/admin/meetup-location/toggle/{loc['location_id']}", follow_redirects=True)

        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid2}', data={'quantity': '1'})
        chk_after = self.client.get('/checkout')
        self.assertNotIn(b'CMSTest Student Activity Center', chk_after.data)
        bad_chk = self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'Google Pay',
            'meetup_point': 'CMSTest Student Activity Center',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertIn(b'Please choose a valid campus meetup point', bad_chk.data)
        self.client.post('/cart/clear')

        db = get_db()
        hist_ord = db.execute("SELECT order_id, meetup_point FROM orders WHERE delivery_note = 'CMSTest Order Note'").fetchone()
        db.close()
        self.assertIsNotNone(hist_ord)
        self.assertEqual(hist_ord['meetup_point'], 'CMSTest Student Activity Center')

    def test_05_sidebar_cms_navigation_and_csrf_audit(self):
        """All new CMS admin routes render the Content Management sidebar and all POST forms include CSRF."""
        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        for path in [
            '/admin',
            '/admin/products',
            '/admin/product/add',
            '/admin/categories',
            '/admin/offers-announcements',
            '/admin/banners',
            '/admin/meetup-locations',
        ]:
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"GET {path} returned {res.status_code}")
            self.assertIn(b'Content Management', res.data)
            self.assertIn(b'/admin/offers-announcements', res.data)
            self.assertIn(b'/admin/banners', res.data)
            self.assertIn(b'/admin/meetup-locations', res.data)
            self.assertIn(b'Admin Profile', res.data)

        import pathlib
        tpl_root = pathlib.Path(app.root_path) / 'templates'
        missing_csrf = []
        for path in tpl_root.rglob('*.html'):
            txt = path.read_text(encoding='utf-8')
            for m in re.finditer(r'(?is)<form\b[^>]*method=["\']POST["\'][^>]*>(.*?)</form>', txt):
                if 'csrf_token' not in m.group(1):
                    missing_csrf.append(str(path.relative_to(app.root_path)))
        self.assertEqual(missing_csrf, [])


class TestPurchasedProductPersistenceAndGuards(unittest.TestCase):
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
        os.environ['OTP_TEST_MODE'] = 'True'
        app.config['WTF_CSRF_ENABLED'] = False
        with self.client.session_transaction() as sess:
            sess.clear()

    def _login(self, uid, name, email, role='Student'):
        with self.client.session_transaction() as sess:
            sess['user_id'] = uid
            sess['name'] = name
            sess['email'] = email
            sess['role'] = role
            sess['profile'] = 'default_avatar.png'

    def test_01_isolated_temp_database_never_touches_live_db(self):
        """Tests run strictly against a temporary DB path rather than live marketplace.db."""
        import database as db_mod
        live_path = os.path.join(os.path.dirname(os.path.abspath(db_mod.__file__)), 'marketplace.db')
        self.assertNotEqual(os.path.abspath(db_mod.DB_PATH), os.path.abspath(live_path))
        self.assertEqual(os.environ.get('MARKETPLACE_DB_PATH'), db_mod.DB_PATH)

    def test_02_complete_purchase_flow_hides_sold_product_and_persists_across_restart(self):
        """Failed payment preserves availability; successful checkout marks sold, hides on Explore/Home, and persists across init_db/seed_db restart."""
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (2, 1, 'PersistTest Oscilloscope Probe', 'Persistence verification item', 450.00, 'Like New', 'default_product.png', 'available')
        """)
        pid = cur.lastrowid
        db.commit()
        db.close()

        # 1. Initially available on Explore and Homepage
        self.assertIn(b'PersistTest Oscilloscope Probe', self.client.get('/products?search=PersistTest').data)
        self.assertIn(b'PersistTest Oscilloscope Probe', self.client.get('/').data)

        # 2. Failed payment keeps product available and visible
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})
        fail_res = self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'Google Pay',
            'meetup_point': 'Central Library Lawn',
            'simulate_outcome': 'failed',
        }, follow_redirects=True)
        self.assertIn(b'Payment Failed', fail_res.data)

        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'available')
        db.close()
        self.assertIn(b'PersistTest Oscilloscope Probe', self.client.get('/products?search=PersistTest').data)
        self.assertIn(b'PersistTest Oscilloscope Probe', self.client.get('/').data)

        # 3. Successful payment permanently sets product status to sold and hides from Explore & Homepage
        ok_res = self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'Google Pay',
            'meetup_point': 'Central Library Lawn',
            'simulate_outcome': 'success',
        }, follow_redirects=True)
        self.assertIn(b'Payment Successful!', ok_res.data)

        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'sold')
        db.close()
        self.assertNotIn(b'PersistTest Oscilloscope Probe', self.client.get('/products?search=PersistTest').data)
        self.assertNotIn(b'PersistTest Oscilloscope Probe', self.client.get('/').data)

        # 4. Simulate server restart (init_db + seed_db + fresh client): product remains sold & hidden
        seed_db()
        fresh_client = app.test_client()
        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'sold')
        db.close()
        self.assertNotIn(b'PersistTest Oscilloscope Probe', fresh_client.get('/products?search=PersistTest').data)
        self.assertNotIn(b'PersistTest Oscilloscope Probe', fresh_client.get('/').data)

    def test_03_prevent_accidental_relist_without_explicit_confirmation(self):
        """Purchased sold items cannot be accidentally restored via toggle or edit without confirm_relist=1; Delivered cancellations do not relist."""
        db = get_db()
        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (2, 1, 'GuardTest Textbook Set', 'Guard verification item', 399.00, 'Good', 'default_product.png', 'available')
        """)
        pid = cur.lastrowid
        db.commit()
        db.close()

        # Complete purchase
        self._login(3, 'Priya Patel', 'priya@college.com')
        self.client.post(f'/cart/add/{pid}', data={'quantity': '1'})
        self.client.post('/checkout', data={
            'payment_category': 'upi',
            'upi_app': 'PhonePe',
            'meetup_point': 'Central Library Lawn',
            'simulate_outcome': 'success',
        }, follow_redirects=True)

        db = get_db()
        oid = db.execute("SELECT order_id FROM order_items WHERE product_id = ? ORDER BY order_id DESC LIMIT 1", (pid,)).fetchone()['order_id']
        db.close()

        # Seller quick toggle is blocked from flipping purchased item to available
        self._login(2, 'Rahul Sharma', 'rahul@college.com')
        tog = self.client.post(f'/product/toggle_status/{pid}', follow_redirects=True)
        self.assertIn(b'already been purchased', tog.data)

        # Seller edit without confirm_relist=1 keeps status sold
        s_edit = self.client.post(f'/product/edit/{pid}', data={
            'product_name': 'GuardTest Textbook Set Edited',
            'category_id': '1',
            'price': '399.00',
            'condition': 'Good',
            'status': 'available',
            'description': 'Edited without relist checkbox.',
        }, follow_redirects=True)
        self.assertIn(b'Confirm Intentional Relist', s_edit.data)
        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'sold')
        db.close()

        # Admin edit without confirm_relist=1 also keeps status sold
        self._login(1, 'Admin User', 'admin@college.com', role='Admin')
        a_edit = self.client.post(f'/admin/product/edit/{pid}', data={
            'product_name': 'GuardTest Textbook Set Edited',
            'category_id': '1',
            'price': '399.00',
            'condition': 'Good',
            'stock_quantity': '1',
            'status': 'available',
            'description': 'Admin edit without relist confirm.',
        }, follow_redirects=True)
        self.assertIn(b'Confirm Intentional Relist', a_edit.data)
        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'sold')
        db.close()

        # Delivered order later marked Cancelled by Admin must NOT restore product to available
        self.client.post(f'/admin/order/update_status/{oid}', data={'status': 'Delivered'}, follow_redirects=True)
        self.client.post(f'/admin/order/update_status/{oid}', data={'status': 'Cancelled'}, follow_redirects=True)
        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'sold')
        db.close()

        # Intentional Admin relist WITH confirm_relist=1 succeeds
        relist_ok = self.client.post(f'/admin/product/edit/{pid}', data={
            'product_name': 'GuardTest Textbook Set Relisted',
            'category_id': '1',
            'price': '399.00',
            'condition': 'Good',
            'stock_quantity': '1',
            'status': 'available',
            'confirm_relist': '1',
            'description': 'Intentional relist.',
        }, follow_redirects=True)
        self.assertEqual(relist_ok.status_code, 200)
        db = get_db()
        self.assertEqual(db.execute("SELECT status FROM products WHERE product_id = ?", (pid,)).fetchone()['status'], 'available')
        db.close()

    def test_04_login_redirect_after_post_only_action_never_returns_405(self):
        """Unauthenticated POST to /cart/add/<pid> or /wishlist/add/<pid> + login OTP flow must never redirect via GET to a POST-only URL (405)."""
        # 1. Anonymous user clicks Add to Cart from product page /product/1
        unauth_res = self.client.post(
            '/cart/add/1',
            data={'quantity': '1'},
            headers={'Referer': 'http://localhost/product/1'},
            follow_redirects=False,
        )
        self.assertEqual(unauth_res.status_code, 302)
        login_loc = unauth_res.headers['Location']
        self.assertIn('/login', login_loc)
        self.assertNotIn('/cart/add/1', login_loc)

        # 2. Anonymous POST with no Referer (or POST-only /login?next=/cart/add/1) -> direct login redirects cleanly without 405
        login_res = self.client.post(
            '/login?next=/cart/add/1',
            data={'email': 'rahul@college.com', 'password': 'rahul123'},
            follow_redirects=True,
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Welcome back, Rahul Sharma', login_res.data)
        self.assertNotEqual(login_res.status_code, 405)

        # 3. Logged-out Wishlist POST redirects login `next` back to safe GET page, never /wishlist/add/1
        with self.client.session_transaction() as sess:
            sess.clear()
        w_res = self.client.post(
            '/wishlist/add/1',
            headers={'Referer': 'http://localhost/products'},
            follow_redirects=False,
        )
        self.assertEqual(w_res.status_code, 302)
        self.assertNotIn('/wishlist/add/1', w_res.headers['Location'])

    def test_05_forgot_password_otp_expiry_resend_and_direct_login(self):
        """Forgot password verifies 5-min OTP expiry, enforces resend cooldown, updates password, and allows direct login."""
        with self.client.session_transaction() as sess:
            sess.clear()

        # 1. Request password reset OTP
        fp_res = self.client.post('/forgot-password', data={'email': 'priya@college.com'}, follow_redirects=True)
        self.assertEqual(fp_res.status_code, 200)
        self.assertIn(b'Reset Your Password', fp_res.data)

        # 2. Enforce 30s resend cooldown immediately after request
        cool_res = self.client.post('/resend-reset-otp', follow_redirects=True)
        self.assertIn(b'Please wait', cool_res.data)

        # 3. Expire reset OTP and verify backend rejects expired OTP even if password matches
        db = get_db()
        expired_at = (datetime.now() - timedelta(minutes=6)).strftime('%Y-%m-%d %H:%M:%S')
        db.execute(
            "UPDATE email_otp SET otp_hash = ?, expires_at = ? WHERE email = 'priya@college.com' AND purpose = 'reset'",
            (generate_password_hash('222333'), expired_at),
        )
        db.commit()
        db.close()

        exp_res = self.client.post('/reset-password', data={
            'otp': '222333',
            'new_password': 'priyanewpass123',
            'confirm_password': 'priyanewpass123',
        }, follow_redirects=True)
        self.assertIn(b'reset OTP has expired', exp_res.data)

        # 4. Allow resend once cooldown elapses, then reset password with new OTP and log in directly
        with self.client.session_transaction() as sess:
            sess['reset_resend_at'] = (datetime.now() - timedelta(seconds=5)).strftime('%Y-%m-%d %H:%M:%S')
        resend_ok = self.client.post('/resend-reset-otp', follow_redirects=True)
        self.assertIn(b'fresh reset code has been sent', resend_ok.data)

        db = get_db()
        db.execute(
            "UPDATE email_otp SET otp_hash = ? WHERE email = 'priya@college.com' AND purpose = 'reset'",
            (generate_password_hash('444555'),),
        )
        db.commit()
        db.close()

        reset_ok = self.client.post('/reset-password', data={
            'otp': '444555',
            'new_password': 'priyanewpass123',
            'confirm_password': 'priyanewpass123',
        }, follow_redirects=True)
        self.assertIn(b'Your password has been reset successfully', reset_ok.data)

        # 5. Direct login with new password (no OTP required)
        login_res = self.client.post('/login', data={
            'email': 'priya@college.com',
            'password': 'priyanewpass123',
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Welcome back, Priya Patel', login_res.data)

    def test_06_profile_change_password_otp_flow_and_security(self):
        """Profile Change Password enforces backend OTP, expiry, resend cooldown, attempt limit, and cross-user isolation."""
        # Log in as Priya Patel (student)
        self.client.post('/login', data={
            'email': 'priya@college.com',
            'password': 'priyanewpass123',
        }, follow_redirects=True)

        # 1. Idle stage shows Send OTP button and Current Password prompt
        idle_res = self.client.get('/profile')
        self.assertEqual(idle_res.status_code, 200)
        self.assertIn(b'Send OTP', idle_res.data)

        # 2. Direct change_password before OTP verification fails and does not alter password
        direct_res = self.client.post('/profile', data={
            'action': 'change_password',
            'current_password': 'priyanewpass123',
            'new_password': 'hackedPassword123',
            'confirm_password': 'hackedPassword123',
        }, follow_redirects=True)
        self.assertIn(b'Please verify your email OTP before changing your password', direct_res.data)

        # 3. Wrong current password cannot trigger OTP
        bad_pwd_otp = self.client.post('/profile', data={
            'action': 'send_password_otp',
            'current_password': 'wrongpassword',
        }, follow_redirects=True)
        self.assertIn(b'Current password is incorrect', bad_pwd_otp.data)

        # 4. Valid current password sends hashed OTP linked to Priya's email & purpose='password_change'
        send_ok = self.client.post('/profile', data={
            'action': 'send_password_otp',
            'current_password': 'priyanewpass123',
        }, follow_redirects=True)
        self.assertIn(b'6-digit verification OTP has been sent to priya@college.com', send_ok.data)
        self.assertIn(b'Verify OTP', send_ok.data)

        db = get_db()
        otp_row = db.execute(
            "SELECT * FROM email_otp WHERE email = 'priya@college.com' AND purpose = 'password_change'"
        ).fetchone()
        self.assertIsNotNone(otp_row)
        # Ensure OTP stored is hashed, not plaintext 6 digits
        self.assertNotEqual(len(otp_row['otp_hash']), 6)
        db.execute(
            "UPDATE email_otp SET otp_hash = ? WHERE email = 'priya@college.com' AND purpose = 'password_change'",
            (generate_password_hash('112233'),),
        )
        db.commit()
        db.close()

        # 5. Cross-user isolation: Rahul cannot verify Priya's OTP or hijack her verified session
        rahul_client = app.test_client()
        rahul_client.post('/login', data={'email': 'rahul@college.com', 'password': 'rahul123'}, follow_redirects=True)
        cross_verify = rahul_client.post('/profile', data={
            'action': 'verify_password_otp',
            'otp': '112233',
        }, follow_redirects=True)
        self.assertIn(b'OTP session expired', cross_verify.data)
        cross_change = rahul_client.post('/profile', data={
            'action': 'change_password',
            'current_password': 'rahul123',
            'new_password': 'rahulBypass123',
            'confirm_password': 'rahulBypass123',
        }, follow_redirects=True)
        self.assertIn(b'Please verify your email OTP before changing your password', cross_change.data)

        # 6. Resend cooldown enforced within 30s
        cool_res = self.client.post('/profile', data={'action': 'resend_password_otp'}, follow_redirects=True)
        self.assertIn(b'Please wait', cool_res.data)

        # 7. Expired OTP (5-min expiry) rejected on backend
        db = get_db()
        expired_at = (datetime.now() - timedelta(minutes=6)).strftime('%Y-%m-%d %H:%M:%S')
        db.execute(
            "UPDATE email_otp SET expires_at = ? WHERE email = 'priya@college.com' AND purpose = 'password_change'",
            (expired_at,),
        )
        db.commit()
        db.close()
        exp_res = self.client.post('/profile', data={
            'action': 'verify_password_otp',
            'otp': '112233',
        }, follow_redirects=True)
        self.assertIn(b'OTP has expired (5-minute limit)', exp_res.data)

        # 8. Resend OTP allowed after 30s cooldown; wrong OTP decrements attempts to lockout at 5
        db = get_db()
        past_resend = (datetime.now() - timedelta(seconds=5)).strftime('%Y-%m-%d %H:%M:%S')
        db.execute(
            "UPDATE email_otp SET resend_available_at = ? WHERE email = 'priya@college.com' AND purpose = 'password_change'",
            (past_resend,),
        )
        db.commit()
        db.close()

        resend_ok = self.client.post('/profile', data={'action': 'resend_password_otp'}, follow_redirects=True)
        self.assertIn(b'fresh 6-digit verification OTP has been sent to priya@college.com', resend_ok.data)

        db = get_db()
        db.execute(
            "UPDATE email_otp SET otp_hash = ? WHERE email = 'priya@college.com' AND purpose = 'password_change'",
            (generate_password_hash('778899'),),
        )
        db.commit()
        db.close()

        for wrong_attempt in range(4):
            w_res = self.client.post('/profile', data={
                'action': 'verify_password_otp',
                'otp': '000000',
            }, follow_redirects=True)
            self.assertIn(b'Incorrect verification code', w_res.data)

        lock_res = self.client.post('/profile', data={
            'action': 'verify_password_otp',
            'otp': '000000',
        }, follow_redirects=True)
        self.assertIn(b'Maximum verification attempts (5) exceeded', lock_res.data)

        # 9. Re-send fresh OTP, verify it, validate mismatch rejection, then update password cleanly
        self.client.post('/profile', data={
            'action': 'send_password_otp',
            'current_password': 'priyanewpass123',
        }, follow_redirects=True)
        db = get_db()
        db.execute(
            "UPDATE email_otp SET otp_hash = ? WHERE email = 'priya@college.com' AND purpose = 'password_change'",
            (generate_password_hash('334455'),),
        )
        db.commit()
        db.close()

        verified_res = self.client.post('/profile', data={
            'action': 'verify_password_otp',
            'otp': '334455',
        }, follow_redirects=True)
        self.assertIn(b'OTP verified!', verified_res.data)
        self.assertIn(b'Confirm New Password', verified_res.data)

        mismatch_res = self.client.post('/profile', data={
            'action': 'change_password',
            'current_password': 'priyanewpass123',
            'new_password': 'priyaFinalPass123',
            'confirm_password': 'differentPass123',
        }, follow_redirects=True)
        self.assertIn(b'New passwords do not match', mismatch_res.data)

        change_ok = self.client.post('/profile', data={
            'action': 'change_password',
            'current_password': 'priyanewpass123',
            'new_password': 'priyaFinalPass123',
            'confirm_password': 'priyaFinalPass123',
        }, follow_redirects=True)
        self.assertEqual(change_ok.status_code, 200)
        self.assertIn(b'Password changed successfully.', change_ok.data)

        # Confirm single-use session cleared & new password works on login
        with self.client.session_transaction() as sess:
            sess.clear()
        login_final = self.client.post('/login', data={
            'email': 'priya@college.com',
            'password': 'priyaFinalPass123',
        }, follow_redirects=True)
        self.assertEqual(login_final.status_code, 200)
        self.assertIn(b'Welcome back, Priya Patel', login_final.data)

    def test_07_admin_banner_and_announcement_modal_crud_and_layering(self):
        """Admin Announcement & Banner modals are un-trapped from cm-main-shell, render image previews, and save/edit/upload cleanly."""
        css_path = os.path.join(app.root_path, 'static', 'css', 'style.css')
        js_path = os.path.join(app.root_path, 'static', 'js', 'main.js')
        with open(css_path, 'r', encoding='utf-8') as f:
            css_text = f.read()
        with open(js_path, 'r', encoding='utf-8') as f:
            js_text = f.read()

        # Main shell must NOT create a z-index:2 stacking context that traps .modal beneath .modal-backdrop
        self.assertNotIn('body > main.cm-main-shell,\nbody > footer.cm-footer {\n  position: relative;\n  z-index: 2;', css_text)
        self.assertIn('.modal-backdrop {\n  z-index: 1060 !important;\n}', css_text)
        self.assertIn('.modal {\n  z-index: 1065 !important;\n}', css_text)
        self.assertIn('document.body.appendChild(modalEl)', js_text)

        # Log in as Admin
        with self.client.session_transaction() as sess:
            sess.clear()
        self.client.post('/login', data={'email': 'admin@college.com', 'password': 'admin123'}, follow_redirects=True)

        # Inspect Offers & Announcements page + modals
        oa_page = self.client.get('/admin/offers-announcements')
        self.assertEqual(oa_page.status_code, 200)
        for token in (b'id="announcementModal"', b'id="annTitle"', b'id="annDesc"', b'id="annImgPreview"', b'Save Announcement'):
            self.assertIn(token, oa_page.data)

        # Inspect Homepage Banners page + modal + preview + fields
        ban_page = self.client.get('/admin/banners')
        self.assertEqual(ban_page.status_code, 200)
        for token in (
            b'id="bannerModal"', b'id="bannerTitle"', b'id="bannerSubtitle"',
            b'id="bannerImageInput"', b'id="bannerImgPreview"', b'id="bannerStart"',
            b'id="bannerEnd"', b'id="bannerBtnLink"', b'id="bannerActive"', b'Save Banner'
        ):
            self.assertIn(token, ban_page.data)

        uploaded_files = []
        try:
            # Create & Edit Announcement with uploaded image
            ann_create = self.client.post('/admin/announcement/save', data={
                'title': 'Modal Test Campus Announcement',
                'description': 'Testing announcement create and image upload',
                'start_date': '2026-12-01',
                'end_date': '2026-12-31',
                'is_published': '1',
                'image': (_make_png_bytes((172, 59, 97)), 'ann_test.png'),
            }, content_type='multipart/form-data', follow_redirects=True)
            self.assertEqual(ann_create.status_code, 200)
            self.assertIn(b'Modal Test Campus Announcement', ann_create.data)

            db = get_db()
            ann_row = db.execute("SELECT * FROM announcements WHERE title = 'Modal Test Campus Announcement'").fetchone()
            db.close()
            self.assertIsNotNone(ann_row)
            self.assertIsNotNone(ann_row['image'])
            uploaded_files.append(ann_row['image'])
            self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, ann_row['image'])))

            ann_edit = self.client.post('/admin/announcement/save', data={
                'announcement_id': str(ann_row['announcement_id']),
                'title': 'Modal Test Announcement Edited',
                'description': 'Edited description',
                'start_date': '2026-12-02',
                'end_date': '2026-12-25',
                'is_published': '0',
            }, content_type='multipart/form-data', follow_redirects=True)
            self.assertEqual(ann_edit.status_code, 200)
            self.assertIn(b'Modal Test Announcement Edited', ann_edit.data)

            # Create & Edit Homepage Banner with uploaded image
            ban_create = self.client.post('/admin/banner/save', data={
                'title': 'Modal Test Banner Title',
                'subtitle': 'Modal Test Banner Description',
                'button_text': 'Explore Now',
                'button_link': '/products',
                'display_order': '2',
                'start_date': '2026-12-01',
                'end_date': '2026-12-31',
                'is_active': '1',
                'image': (_make_png_bytes((18, 60, 105)), 'banner_test.png'),
            }, content_type='multipart/form-data', follow_redirects=True)
            self.assertEqual(ban_create.status_code, 200)
            self.assertIn(b'Modal Test Banner Title', ban_create.data)

            db = get_db()
            ban_row = db.execute("SELECT * FROM homepage_banners WHERE title = 'Modal Test Banner Title'").fetchone()
            db.close()
            self.assertIsNotNone(ban_row)
            self.assertEqual(ban_row['subtitle'], 'Modal Test Banner Description')
            self.assertEqual(ban_row['button_link'], '/products')
            self.assertEqual(ban_row['is_active'], 1)
            self.assertIsNotNone(ban_row['image'])
            uploaded_files.append(ban_row['image'])
            self.assertTrue(os.path.isfile(os.path.join(UPLOAD_FOLDER, ban_row['image'])))

            ban_edit = self.client.post('/admin/banner/save', data={
                'banner_id': str(ban_row['banner_id']),
                'title': 'Modal Test Banner Edited',
                'subtitle': 'Edited banner subtitle',
                'button_text': 'Shop',
                'button_link': '/products?sort=newest',
                'display_order': '3',
                'start_date': '2026-12-03',
                'end_date': '2026-12-20',
                'is_active': '0',
                'remove_image': '1',
            }, content_type='multipart/form-data', follow_redirects=True)
            self.assertEqual(ban_edit.status_code, 200)
            self.assertIn(b'Modal Test Banner Edited', ban_edit.data)

            db = get_db()
            edited_ban = db.execute("SELECT * FROM homepage_banners WHERE banner_id = ?", (ban_row['banner_id'],)).fetchone()
            db.close()
            self.assertEqual(edited_ban['title'], 'Modal Test Banner Edited')
            self.assertEqual(edited_ban['is_active'], 0)
            self.assertIsNone(edited_ban['image'])
        finally:
            for fname in uploaded_files:
                fpath = os.path.join(UPLOAD_FOLDER, os.path.basename(fname))
                if os.path.isfile(fpath):
                    os.remove(fpath)


if __name__ == '__main__':
    unittest.main()
