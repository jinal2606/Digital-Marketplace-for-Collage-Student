import unittest
import sqlite3
import os
import smtplib
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta
from werkzeug.security import check_password_hash, generate_password_hash
from app import app
from database import get_db, init_db
from email_service import render_otp_email_content
from test_db_helper import IsolatedTestDB

class TestOTPVerification(unittest.TestCase):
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
        # Clean up any leftover test OTPs or test users
        os.environ['OTP_TEST_MODE'] = 'True'
        db = get_db()
        db.execute("DELETE FROM email_otp WHERE email LIKE 'test_%@college.com'")
        db.execute("DELETE FROM users WHERE email LIKE 'test_%@college.com'")
        db.commit()
        db.close()

    def test_01_otp_registration_flow(self):
        """User registers -> Validates info -> Generates 6-digit OTP -> Stored securely."""
        email = 'test_student1@college.com'
        res = self.client.post('/register', data={
            'name': 'OTP Test Student',
            'email': email,
            'password': 'password123',
            'confirm_password': 'password123',
            'phone': '9876543210',
            'role': 'Student'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Verify Your Email', res.data)

        db = get_db()
        # Verify user is NOT yet in users table
        u = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        self.assertIsNone(u, "User account should NOT exist before OTP verification!")

        # Verify record in email_otp
        pending = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
        self.assertIsNotNone(pending)
        self.assertEqual(pending['name'], 'OTP Test Student')
        self.assertEqual(pending['attempts'], 0)
        # Verify OTP is stored as a hash, not plaintext
        self.assertTrue(
            pending['otp_hash'].startswith('scrypt:') or pending['otp_hash'].startswith('pbkdf2:'),
            "OTP must be hashed in the database!"
        )
        db.close()

    def test_02_otp_verification_success(self):
        """Entering correct OTP creates user account, initializes cart, and removes OTP record."""
        email = 'test_student2@college.com'
        db = get_db()
        now = datetime.now()
        exp = now + timedelta(minutes=5)
        resend = now + timedelta(seconds=30)
        raw_otp = '654321'

        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, 'Verified Student', ?, '9876500000', 'Student', 0, ?, ?, ?)
        """, (
            email, generate_password_hash(raw_otp), generate_password_hash('studentpass'),
            now.strftime('%Y-%m-%d %H:%M:%S'), exp.strftime('%Y-%m-%d %H:%M:%S'), resend.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = email

        # Submit correct OTP
        res = self.client.post('/verify-otp', data={'otp': raw_otp}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Email verified successfully', res.data)

        db = get_db()
        # User now created with is_verified = 1
        created_user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        self.assertIsNotNone(created_user)
        self.assertEqual(created_user['name'], 'Verified Student')
        self.assertEqual(created_user['is_verified'], 1)

        # Cart initialized for user
        cart = db.execute("SELECT * FROM cart WHERE user_id = ?", (created_user['user_id'],)).fetchone()
        self.assertIsNotNone(cart)

        # OTP deleted from pending
        rem_otp = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
        self.assertIsNone(rem_otp)
        db.close()

    def test_03_incorrect_attempts_limit_enforced(self):
        """Enforce maximum 5 incorrect OTP attempts."""
        email = 'test_student3@college.com'
        db = get_db()
        now = datetime.now()
        exp = now + timedelta(minutes=5)
        resend = now + timedelta(seconds=30)

        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, 'Attempt Student', ?, '9876500000', 'Student', 0, ?, ?, ?)
        """, (
            email, generate_password_hash('123456'), generate_password_hash('pass123'),
            now.strftime('%Y-%m-%d %H:%M:%S'), exp.strftime('%Y-%m-%d %H:%M:%S'), resend.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = email

        # 4 wrong attempts
        for i in range(1, 5):
            res = self.client.post('/verify-otp', data={'otp': '999999'}, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            expected_remaining = 5 - i
            self.assertIn(f'{expected_remaining} attempt(s) remaining'.encode(), res.data)

        # 5th wrong attempt -> exceeds limit and deletes pending record
        res5 = self.client.post('/verify-otp', data={'otp': '999999'}, follow_redirects=True)
        self.assertEqual(res5.status_code, 200)
        self.assertIn(b'Maximum verification attempts (5) exceeded', res5.data)

        db = get_db()
        pending = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
        self.assertIsNone(pending, "Record should be removed after 5 failed attempts")
        db.close()

    def test_04_otp_expiration_enforced(self):
        """OTP expired after 5 minutes must be rejected."""
        email = 'test_student4@college.com'
        db = get_db()
        # Set expiration 2 minutes in the past
        past_time = datetime.now() - timedelta(minutes=2)
        create_time = past_time - timedelta(minutes=5)
        resend_time = past_time

        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, 'Expired Student', ?, '9876500000', 'Student', 0, ?, ?, ?)
        """, (
            email, generate_password_hash('112233'), generate_password_hash('pass123'),
            create_time.strftime('%Y-%m-%d %H:%M:%S'), past_time.strftime('%Y-%m-%d %H:%M:%S'), resend_time.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = email

        res = self.client.post('/verify-otp', data={'otp': '112233'}, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Your OTP has expired', res.data)

    def test_05_resend_cooldown_and_new_otp(self):
        """Resend OTP enforces 30s cooldown and generates a new OTP upon request."""
        email = 'test_student5@college.com'
        db = get_db()
        now = datetime.now()
        exp = now + timedelta(minutes=5)
        # Cooldown active for next 25 seconds
        resend_active = now + timedelta(seconds=25)

        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, 'Cooldown Student', ?, '9876500000', 'Student', 2, ?, ?, ?)
        """, (
            email, generate_password_hash('111111'), generate_password_hash('pass123'),
            now.strftime('%Y-%m-%d %H:%M:%S'), exp.strftime('%Y-%m-%d %H:%M:%S'), resend_active.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = email

        # Try resend while cooldown is active -> blocked
        res_blocked = self.client.post('/resend-otp', data={'email': email}, follow_redirects=True)
        self.assertIn(b'Please wait', res_blocked.data)

        # Update cooldown to past (ready for resend)
        db = get_db()
        db.execute("UPDATE email_otp SET resend_available_at = datetime('now', '-5 seconds') WHERE email = ?", (email,))
        db.commit()
        db.close()

        # Resend allowed -> resets attempts to 0 and updates expiration
        res_allowed = self.client.post('/resend-otp', data={'email': email}, follow_redirects=True)
        self.assertEqual(res_allowed.status_code, 200)

        db = get_db()
        updated = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
        self.assertEqual(updated['attempts'], 0)
        self.assertFalse(check_password_hash(updated['otp_hash'], '111111'), "New OTP hash must differ from old OTP!")
        db.close()

    def test_06_already_registered_email_prevention(self):
        """Prevent registration with an already registered and verified email."""
        res = self.client.post('/register', data={
            'name': 'Duplicate User',
            'email': 'rahul@college.com', # Pre-seeded user
            'password': 'password123',
            'confirm_password': 'password123',
            'phone': '9876543210',
            'role': 'Student'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'An account with this email already exists', res.data)

    def test_07_unverified_user_cannot_login(self):
        """Do not allow login until email verification is completed."""
        unverified_email = 'test_unverified@college.com'
        db = get_db()
        db.execute("""
            INSERT INTO users (name, email, password, phone, profile, role, is_active, is_verified)
            VALUES ('Unverified User', ?, ?, '9876500000', 'default_avatar.png', 'Student', 1, 0)
        """, (unverified_email, generate_password_hash('securepass123')))
        db.commit()
        db.close()

        res = self.client.post('/login', data={
            'email': unverified_email,
            'password': 'securepass123'
        }, follow_redirects=True)

        self.assertIn(b'Your email address has not been verified yet', res.data)

    def test_08_direct_login_with_email_or_mobile_no_otp(self):
        """Login succeeds directly with Email or Mobile Number + Password without sending any OTP."""
        with self.client.session_transaction() as sess:
            sess.clear()

        # 1. Invalid credentials show error message and do not sign in
        bad_res = self.client.post('/login', data={
            'email': 'rahul@college.com',
            'password': 'wrongpassword'
        }, follow_redirects=True)
        self.assertEqual(bad_res.status_code, 200)
        self.assertIn(b'Invalid email/mobile number or password', bad_res.data)
        with self.client.session_transaction() as sess:
            self.assertNotIn('user_id', sess)

        # 2. Student login with Email + Password goes straight to Dashboard with NO OTP sent
        with patch('app.send_otp_email') as mock_send:
            res = self.client.post('/login', data={
                'email': 'rahul@college.com',
                'password': 'rahul123'
            }, follow_redirects=True)
            mock_send.assert_not_called()

        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Welcome back, Rahul Sharma', res.data)
        self.assertIn(b'Student Dashboard', res.data)
        with self.client.session_transaction() as sess:
            self.assertIn('user_id', sess)
            self.assertEqual(sess.get('email'), 'rahul@college.com')
            self.assertIsNone(sess.get('pending_otp_purpose'))

        db = get_db()
        pending = db.execute("SELECT * FROM email_otp WHERE email = ? AND purpose = 'login'", ('rahul@college.com',)).fetchone()
        self.assertIsNone(pending, "No login OTP should be created in email_otp!")
        db.close()

        self.client.get('/logout')

        # 3. Student login with Mobile Number + Password goes straight to Dashboard
        with patch('app.send_otp_email') as mock_send:
            phone_res = self.client.post('/login', data={
                'email': '9876543211',
                'password': 'rahul123'
            }, follow_redirects=True)
            mock_send.assert_not_called()
        self.assertEqual(phone_res.status_code, 200)
        self.assertIn(b'Welcome back, Rahul Sharma', phone_res.data)
        self.client.get('/logout')

        # 4. Admin login goes straight to Admin Dashboard without OTP
        with patch('app.send_otp_email') as mock_send:
            admin_res = self.client.post('/login', data={
                'email': 'admin@college.com',
                'password': 'admin123'
            }, follow_redirects=True)
            mock_send.assert_not_called()
        self.assertEqual(admin_res.status_code, 200)
        self.assertIn(b'Admin Control Center', admin_res.data)
        self.client.get('/logout')

    def test_09_email_template_design(self):
        """Verify email content is clear for both account verification and sign-in."""
        plain, html = render_otp_email_content('Aman Singh', '584920')
        
        # Plain text requirements
        self.assertIn('Digital Marketplace for College Students', plain)
        self.assertIn('Aman Singh', plain)
        self.assertIn('584920', plain)
        self.assertIn('5 minutes', plain)
        self.assertIn('Do not share your OTP with anyone', plain)

        # HTML requirements
        self.assertIn('Digital Marketplace for College Students', html)
        self.assertIn('Aman Singh', html)
        self.assertIn('584920', html)
        self.assertIn('Valid for 5 minutes', html)
        self.assertIn('Do not share your OTP with anyone', html)

        login_plain, login_html = render_otp_email_content('Aman Singh', '584920', 'login')
        self.assertIn('complete your sign-in', login_plain)
        self.assertIn('sign-in code', login_html)
        self.assertNotIn('Thank you for joining our campus community', login_html)

    def test_10_env_precedence_and_sender_formatting(self):
        """Process env vars are not clobbered by blank .env entries and From header is RFC-valid."""
        from email_service import get_mail_config

        prev_user = os.environ.get('MAIL_USERNAME')
        prev_pass = os.environ.get('MAIL_PASSWORD')
        prev_sender = os.environ.get('MAIL_DEFAULT_SENDER')
        try:
            os.environ['MAIL_USERNAME'] = 'campus.sender@gmail.com'
            os.environ['MAIL_PASSWORD'] = 'abcd efgh ijkl mnop'
            os.environ['MAIL_DEFAULT_SENDER'] = 'Digital Marketplace for College Students'

            cfg = get_mail_config()
            self.assertEqual(cfg['username'], 'campus.sender@gmail.com')
            self.assertEqual(cfg['password'], 'abcdefghijklmnop')
            self.assertIn('<campus.sender@gmail.com>', cfg['sender'])
            self.assertIn('Digital Marketplace for College Students', cfg['sender'])
        finally:
            for k, old in [('MAIL_USERNAME', prev_user), ('MAIL_PASSWORD', prev_pass), ('MAIL_DEFAULT_SENDER', prev_sender)]:
                if old is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = old

    def test_11_smtp_failure_rolls_back_and_shows_error(self):
        """When email delivery fails, /register must NOT claim success or create pending OTP."""
        email = 'test_smtp_fail@college.com'
        os.environ['OTP_TEST_MODE'] = 'False'
        prev_user = os.environ.pop('MAIL_USERNAME', None)
        prev_pass = os.environ.pop('MAIL_PASSWORD', None)
        try:
            with patch('email_service._read_dotenv_values', return_value={}):
                res = self.client.post('/register', data={
                    'name': 'Fail Test Student',
                    'email': email,
                    'password': 'password123',
                    'confirm_password': 'password123',
                    'phone': '9876543210',
                    'role': 'Student'
                }, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            self.assertIn(b'Failed to send verification email', res.data)
            self.assertNotIn(b'Verify Your Email', res.data)

            db = get_db()
            pending = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
            db.close()
            self.assertIsNone(pending, "Pending OTP must be rolled back when email sending fails")
        finally:
            os.environ['OTP_TEST_MODE'] = 'True'
            if prev_user is not None:
                os.environ['MAIL_USERNAME'] = prev_user
            if prev_pass is not None:
                os.environ['MAIL_PASSWORD'] = prev_pass

    def test_12_unverified_user_can_reregister_and_verify(self):
        """An unverified user row (is_verified=0) can complete registration & OTP verification cleanly."""
        email = 'test_unverified_recover@college.com'
        db = get_db()
        db.execute("""
            INSERT INTO users (name, email, password, phone, profile, role, is_active, is_verified)
            VALUES ('Old Name', ?, ?, '9000000000', 'default_avatar.png', 'Student', 1, 0)
        """, (email, generate_password_hash('oldpass123')))
        db.commit()
        db.close()

        res = self.client.post('/register', data={
            'name': 'Recovered Student',
            'email': email,
            'password': 'newpassword123',
            'confirm_password': 'newpassword123',
            'phone': '9111111111',
            'role': 'Student'
        }, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Verify Your Email', res.data)

        # Verify with a known OTP hash
        db = get_db()
        db.execute("UPDATE email_otp SET otp_hash = ? WHERE email = ?", (generate_password_hash('424242'), email))
        db.commit()
        db.close()

        res2 = self.client.post('/verify-otp', data={'otp': '424242'}, follow_redirects=True)
        self.assertEqual(res2.status_code, 200)
        self.assertIn(b'Email verified successfully', res2.data)

        db = get_db()
        u = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()
        self.assertEqual(u['is_verified'], 1)
        self.assertEqual(u['name'], 'Recovered Student')
        self.assertTrue(check_password_hash(u['password'], 'newpassword123'))

    def test_13_resend_failure_preserves_existing_otp(self):
        """Failed resend email must not overwrite the valid pending OTP or trigger cooldown."""
        email = 'test_resend_fail@college.com'
        db = get_db()
        now = datetime.now()
        exp = now + timedelta(minutes=5)
        past_resend = now - timedelta(seconds=10)
        orig_hash = generate_password_hash('777888')
        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, 'Resend Student', ?, '9876500000', 'Student', 1, ?, ?, ?)
        """, (
            email, orig_hash, generate_password_hash('pass123'),
            now.strftime('%Y-%m-%d %H:%M:%S'), exp.strftime('%Y-%m-%d %H:%M:%S'), past_resend.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        with self.client.session_transaction() as sess:
            sess['pending_otp_email'] = email

        os.environ['OTP_TEST_MODE'] = 'False'
        prev_user = os.environ.pop('MAIL_USERNAME', None)
        prev_pass = os.environ.pop('MAIL_PASSWORD', None)
        try:
            with patch('email_service._read_dotenv_values', return_value={}):
                res = self.client.post('/resend-otp', data={'email': email}, follow_redirects=True)
            self.assertEqual(res.status_code, 200)
            self.assertIn(b'Failed to send verification code', res.data)

            db = get_db()
            row = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()
            db.close()
            self.assertTrue(check_password_hash(row['otp_hash'], '777888'))
            self.assertEqual(row['attempts'], 1)
        finally:
            os.environ['OTP_TEST_MODE'] = 'True'
            if prev_user is not None:
                os.environ['MAIL_USERNAME'] = prev_user
            if prev_pass is not None:
                os.environ['MAIL_PASSWORD'] = prev_pass

    def test_14_smtp_disconnect_reports_failure_stage(self):
        """Report whether SMTP disconnected during authentication or delivery."""
        from email_service import send_otp_email

        with patch.dict(os.environ, {
            'OTP_TEST_MODE': 'False',
            'MAIL_USERNAME': 'sender@gmail.com',
            'MAIL_PASSWORD': 'valid-test-app-password'
        }):
            for stage in ('authentication', 'message delivery'):
                with self.subTest(stage=stage):
                    server = MagicMock()
                    if stage == 'authentication':
                        server.login.side_effect = smtplib.SMTPServerDisconnected('connection dropped')
                    else:
                        server.sendmail.side_effect = smtplib.SMTPServerDisconnected('connection dropped')
                    connection = MagicMock()
                    connection.__enter__.return_value = server

                    with patch('email_service._open_smtp_connection', return_value=connection):
                        sent, error = send_otp_email('recipient@example.com', '123456')

                    self.assertFalse(sent)
                    self.assertIn(f'during {stage}', error)

    def test_15_login_smtp_prefers_single_plain_auth_and_surfaces_auth_error(self):
        """Restrict advertised PLAIN+LOGIN auth to PLAIN so 535 surfaces as SMTPAuthenticationError."""
        from email_service import send_otp_email

        fake_server = MagicMock(spec=smtplib.SMTP)
        fake_server.esmtp_features = {'auth': 'LOGIN PLAIN XOAUTH2'}
        fake_server.login.side_effect = smtplib.SMTPAuthenticationError(
            535, b'5.7.8 Username and Password not accepted.'
        )
        connection = MagicMock()
        connection.__enter__.return_value = fake_server

        with patch.dict(os.environ, {
            'OTP_TEST_MODE': 'False',
            'MAIL_USERNAME': 'sender@gmail.com',
            'MAIL_PASSWORD': 'bad-password'
        }):
            with patch('email_service._open_smtp_connection', return_value=connection):
                sent, error = send_otp_email('recipient@example.com', '123456')

        self.assertFalse(sent)
        self.assertEqual(fake_server.esmtp_features['auth'], 'PLAIN')
        self.assertIn('Gmail SMTP Authentication Failed', error)

if __name__ == '__main__':
    unittest.main()
