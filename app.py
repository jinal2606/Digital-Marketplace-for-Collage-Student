import os
import re
import csv
import io
import uuid
import secrets
import sqlite3
from functools import wraps
from datetime import datetime, timedelta
from urllib.parse import urlparse
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, abort, Response
)
from flask_wtf.csrf import CSRFProtect, CSRFError
from werkzeug.exceptions import MethodNotAllowed, NotFound
from PIL import Image, UnidentifiedImageError
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import get_db, init_db, seed_db
from email_service import send_otp_email, load_dotenv

# Load environment configuration (.env)
load_dotenv()

app = Flask(__name__)
_secret = os.environ.get('SECRET_KEY', '').strip()
if not _secret:
    # Generate an ephemeral cryptographic key if SECRET_KEY is not configured in env/.env
    _secret = secrets.token_hex(32)
app.secret_key = _secret

# Secure session & CSRF configuration
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('SESSION_COOKIE_SECURE', 'False').lower() in ('true', '1', 'yes')
app.config['WTF_CSRF_TIME_LIMIT'] = 3600

csrf = CSRFProtect(app)

# Upload configuration
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
DEFAULT_IMAGES = {'default_product.png', 'default_avatar.png'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB per uploaded image
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max total request

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_MEETUP_POINTS = {
    'Central Library Lawn',
    'College Canteen Entrance',
    'Department Block Reception',
    'Hostel Gate 1',
    'Sports Complex',
}
DEMO_UPI_APPS = {'Google Pay', 'PhonePe', 'Paytm', 'Other UPI (Demo)'}
DEMO_BANKS = {
    'State Bank of India (SBI)',
    'HDFC Bank',
    'ICICI Bank',
    'Axis Bank',
    'Kotak Mahindra Bank',
    'Bank of Baroda',
}
DEMO_WALLETS = {
    'Paytm Wallet',
    'PhonePe Wallet',
    'Amazon Pay',
    'Mobikwik',
    'Freecharge',
}
ACTIVE_ORDER_STATUSES = ('Confirmed', 'In Progress', 'Delivered')
SELLER_ALLOWED_STATUSES = ('Confirmed', 'In Progress', 'Delivered')
ADMIN_ALLOWED_ORDER_STATUSES = ('Confirmed', 'In Progress', 'Delivered', 'Cancelled')
ALLOWED_REPORT_REASONS = (
    'Fake or Counterfeit Product',
    'Spam or Duplicate Listing',
    'Misleading / Incorrect Information',
    'Inappropriate or Prohibited Content',
    'Suspicious Seller Activity',
    'Other',
)
REPORT_STATUSES = ('Pending', 'Reviewed', 'Resolved')
CATEGORY_ICON_CHOICES = (
    ('fas fa-book-open', 'Books & Study'),
    ('fas fa-laptop-code', 'Electronics'),
    ('fas fa-pencil-ruler', 'Stationery & Art'),
    ('fas fa-tshirt', 'Fashion & Wear'),
    ('fas fa-running', 'Sports & Fitness'),
    ('fas fa-flask', 'Lab Equipment'),
    ('fas fa-couch', 'Furniture & Hostel'),
    ('fas fa-headphones', 'Accessories'),
    ('fas fa-tag', 'Other / General'),
)


def _parse_optional_date(raw_val):
    """Parse optional YYYY-MM-DD date string; returns (date_str_or_none, error_msg_or_none)."""
    val = (raw_val or '').strip()
    if not val:
        return None, None
    try:
        datetime.strptime(val, '%Y-%m-%d')
        return val, None
    except ValueError:
        return None, f"Invalid date '{val}'. Expected YYYY-MM-DD format."


def _validate_safe_banner_link(raw_url):
    """Allow only empty, safe internal paths (/...) or http/https URLs; reject unsafe schemes."""
    val = (raw_url or '').strip()
    if not val:
        return '', None
    if len(val) > 255:
        return None, 'Button link must be 255 characters or fewer.'
    if any(ch.isspace() for ch in val):
        return None, 'Button link cannot contain whitespace.'
    if val.startswith('/'):
        if val.startswith('//') or val.startswith('/\\'):
            return None, 'Unsafe redirect link path is not allowed.'
        return val, None
    parsed = urlparse(val)
    if parsed.scheme in ('http', 'https') and parsed.netloc:
        return val, None
    return None, 'Button link must be a valid internal path (e.g. /products) or http(s) URL.'


def _get_active_meetup_locations(db):
    """Return active admin-approved campus meetup locations ordered by name."""
    return db.execute(
        "SELECT * FROM meetup_locations WHERE is_active = 1 ORDER BY location_name ASC"
    ).fetchall()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def _save_uploaded_image(file_storage, prefix='prod'):
    """Validate extension, file size, and image integrity before saving."""
    if not file_storage or not file_storage.filename:
        return None, None

    safe_orig = secure_filename(file_storage.filename)
    if not safe_orig or not allowed_file(safe_orig):
        return None, f"Invalid file type for '{file_storage.filename}'. Allowed: PNG, JPG, JPEG, GIF, WEBP."

    ext = safe_orig.rsplit('.', 1)[1].lower()
    stream = file_storage.stream
    stream.seek(0, os.SEEK_END)
    size = stream.tell()
    stream.seek(0)

    if size == 0:
        return None, f"Uploaded file '{safe_orig}' is empty."
    if size > MAX_IMAGE_SIZE_BYTES:
        return None, f"Image '{safe_orig}' exceeds the 5 MB per-image limit."

    try:
        with Image.open(stream) as img:
            img.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        return None, f"File '{safe_orig}' is not a valid image."

    stream.seek(0)
    unique_name = f"{prefix}_{uuid.uuid4().hex[:12]}.{ext}"
    file_storage.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_name))
    return unique_name, None


def _delete_unused_image(db, filename):
    """Delete an uploaded file from disk only if no DB row still references it."""
    if not filename or filename in DEFAULT_IMAGES:
        return
    prod_cnt = db.execute("SELECT COUNT(*) FROM products WHERE image = ?", (filename,)).fetchone()[0]
    gal_cnt = db.execute("SELECT COUNT(*) FROM product_images WHERE filename = ?", (filename,)).fetchone()[0]
    user_cnt = db.execute("SELECT COUNT(*) FROM users WHERE profile = ?", (filename,)).fetchone()[0]
    cat_cnt = db.execute("SELECT COUNT(*) FROM categories WHERE image = ?", (filename,)).fetchone()[0]
    ann_cnt = db.execute("SELECT COUNT(*) FROM announcements WHERE image = ?", (filename,)).fetchone()[0]
    ban_cnt = db.execute("SELECT COUNT(*) FROM homepage_banners WHERE image = ?", (filename,)).fetchone()[0]
    if prod_cnt == 0 and gal_cnt == 0 and user_cnt == 0 and cat_cnt == 0 and ann_cnt == 0 and ban_cnt == 0:
        path = os.path.join(app.config['UPLOAD_FOLDER'], os.path.basename(filename))
        if os.path.isfile(path):
            try:
                os.remove(path)
            except OSError:
                pass


def _delete_product_and_images(db, pid, main_image=None):
    """Delete a product listing from the database and clean up any orphaned uploaded images."""
    if main_image is None:
        row = db.execute("SELECT image FROM products WHERE product_id = ?", (pid,)).fetchone()
        main_image = row['image'] if row else None

    imgs_to_check = set()
    if main_image:
        imgs_to_check.add(main_image)
    for row in db.execute("SELECT filename FROM product_images WHERE product_id = ?", (pid,)).fetchall():
        imgs_to_check.add(row['filename'])

    db.execute("DELETE FROM products WHERE product_id = ?", (pid,))
    db.commit()

    for fname in imgs_to_check:
        _delete_unused_image(db, fname)


def _csv_safe(value):
    """Neutralize CSV formula-injection characters (=, +, -, @, tab, CR) on export."""
    if value is None:
        return ''
    text = str(value)
    if text and text[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text


def _paginate(page_raw, per_page, total_count):
    """Compute bounded (page, total_pages, offset) values for pagination."""
    try:
        page = int(page_raw)
    except (TypeError, ValueError):
        page = 1
    total_pages = max(1, (total_count + per_page - 1) // per_page)
    page = max(1, min(page, total_pages))
    offset = (page - 1) * per_page
    return page, total_pages, offset


def _generate_transaction_id():
    """Generate a unique server-side Transaction ID for each demo payment attempt."""
    return f"TXN-CM-{datetime.now().strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(4).upper()}"


def _resolve_demo_payment_method(form):
    """
    Validate and normalize the selected demo payment method without storing
    sensitive card, UPI PIN, or banking credentials.
    Returns (method_label, error_msg).
    """
    category = form.get('payment_category', '').strip().lower()
    legacy_method = form.get('payment_method', '').strip()

    if not category:
        low = legacy_method.lower()
        if 'card' in low:
            category = 'card'
        elif 'net banking' in low or 'netbanking' in low:
            category = 'netbanking'
        elif 'wallet' in low:
            category = 'wallet'
        elif 'cash' in low:
            category = 'cash'
        else:
            category = 'upi'

    if category == 'upi':
        upi_app = form.get('upi_app', '').strip()
        upi_id = form.get('upi_id', '').strip()
        if upi_id and not re.match(r'^[a-zA-Z0-9._-]{2,}@[a-zA-Z0-9]{2,}$', upi_id):
            return None, 'Please enter a valid demo UPI ID (for example: student@okaxis) or leave it blank.'
        if upi_app in DEMO_UPI_APPS:
            return f"UPI - {upi_app} (Demo)", None
        if legacy_method and 'upi' in legacy_method.lower():
            return legacy_method[:80], None
        return 'UPI (Google Pay / PhonePe / Paytm)', None

    if category == 'card':
        holder = form.get('cardholder_name', '').strip()
        card_num = re.sub(r'[\s-]+', '', form.get('card_number', ''))
        expiry = form.get('card_expiry', '').strip()
        cvv = form.get('card_cvv', '').strip()
        # Validate demo card inputs if any were submitted from the UI; never store or log them
        if any([holder, card_num, expiry, cvv]):
            if len(holder) < 2:
                return None, 'Please enter the demo cardholder name.'
            if not card_num.isdigit() or not (13 <= len(card_num) <= 19):
                return None, 'Please enter a valid 16-digit demo card number.'
            if not re.match(r'^(0[1-9]|1[0-2])/\d{2}$', expiry):
                return None, 'Please enter demo card expiry in MM/YY format.'
            if not cvv.isdigit() or not (3 <= len(cvv) <= 4):
                return None, 'Please enter a valid 3 or 4 digit demo CVV.'
        return 'Credit / Debit Card (Demo)', None

    if category == 'netbanking':
        bank_name = form.get('bank_name', '').strip()
        if bank_name in DEMO_BANKS:
            return f"Net Banking - {bank_name} (Demo)", None
        if legacy_method and 'net banking' in legacy_method.lower():
            return legacy_method[:80], None
        return None, 'Please select a demo bank for Net Banking.'

    if category == 'wallet':
        wallet_name = form.get('wallet_name', '').strip()
        if wallet_name in DEMO_WALLETS:
            return f"Wallet - {wallet_name} (Demo)", None
        if legacy_method and 'wallet' in legacy_method.lower():
            return legacy_method[:80], None
        return None, 'Please select a demo wallet option.'

    if category == 'cash':
        return 'Cash on Campus Handover', None

    return None, 'Please choose a valid payment method.'


def _safe_next_url(target):
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.netloc:
        if parsed.netloc != request.host:
            return None
    elif not parsed.path.startswith('/') or parsed.path.startswith('//'):
        return None
    try:
        app.url_map.bind(request.host).match(parsed.path or '/', method='GET')
    except (MethodNotAllowed, NotFound):
        return None
    return target

# ─────────────────────────────────────────────────────────────
# Auth Decorators & Helpers
# ─────────────────────────────────────────────────────────────
def _validate_active_session():
    """Verify the signed-in user exists and is active in DB, syncing role and display fields."""
    uid = session.get('user_id')
    if not uid:
        return None
    db = get_db()
    try:
        user = db.execute(
            "SELECT user_id, name, email, role, profile, is_active FROM users WHERE user_id = ?",
            (uid,)
        ).fetchone()
    finally:
        db.close()

    if not user or not user['is_active']:
        session.clear()
        return None

    session['role'] = user['role']
    session['name'] = user['name']
    session['email'] = user['email']
    session['profile'] = user['profile']
    return user


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            next_target = request.url if request.method in ('GET', 'HEAD') else _safe_next_url(request.referrer)
            if next_target:
                return redirect(url_for('login', next=next_target))
            return redirect(url_for('login'))
        if not _validate_active_session():
            flash('Your account has been deactivated or is no longer active. Please contact the administrator.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'warning')
            return redirect(url_for('login'))
        user = _validate_active_session()
        if not user:
            flash('Your account has been deactivated or is no longer active. Please contact the administrator.', 'danger')
            return redirect(url_for('login'))
        if user['role'] != 'Admin':
            flash('Access denied. Administrator privileges required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated

def get_or_create_cart(db, user_id):
    """Finds or creates a Cart record for the given user_id."""
    cart = db.execute("SELECT * FROM cart WHERE user_id = ?", (user_id,)).fetchone()
    if not cart:
        db.execute("INSERT INTO cart (user_id) VALUES (?)", (user_id,))
        db.commit()
        cart = db.execute("SELECT * FROM cart WHERE user_id = ?", (user_id,)).fetchone()
    return cart


# ─────────────────────────────────────────────────────────────
# Context Processors (Global UI counts)
# ─────────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    cart_count = 0
    wishlist_count = 0
    unread_messages = 0
    pending_reports_count = 0

    if 'user_id' in session:
        uid = session['user_id']
        db = None
        try:
            db = get_db()
            u_row = db.execute("SELECT is_active, role, name, profile FROM users WHERE user_id = ?", (uid,)).fetchone()
            if not u_row or not u_row['is_active']:
                session.clear()
            else:
                session['role'] = u_row['role']
                session['name'] = u_row['name']
                session['profile'] = u_row['profile']

                # Cart count across Cart -> Cart_Items
                c_row = db.execute("""
                    SELECT COALESCE(SUM(ci.quantity), 0) as cnt
                    FROM cart c
                    JOIN cart_items ci ON c.cart_id = ci.cart_id
                    WHERE c.user_id = ?
                """, (uid,)).fetchone()
                if c_row:
                    cart_count = c_row['cnt']

                # Wishlist count
                w_row = db.execute("SELECT COUNT(*) as cnt FROM wishlist WHERE user_id = ?", (uid,)).fetchone()
                if w_row:
                    wishlist_count = w_row['cnt']

                # Unread messages
                m_row = db.execute("SELECT COUNT(*) as cnt FROM messages WHERE receiver_id = ? AND status = 'unread'", (uid,)).fetchone()
                if m_row:
                    unread_messages = m_row['cnt']

                if u_row['role'] == 'Admin':
                    r_row = db.execute("SELECT COUNT(*) as cnt FROM product_reports WHERE status = 'Pending'").fetchone()
                    if r_row:
                        pending_reports_count = r_row['cnt']
        except Exception:
            pass
        finally:
            if db is not None:
                db.close()

    return dict(
        cart_count=cart_count,
        wishlist_count=wishlist_count,
        unread_messages=unread_messages,
        pending_reports_count=pending_reports_count,
        current_year=datetime.now().year
    )


@app.errorhandler(CSRFError)
def handle_csrf_error(error):
    """Gracefully handle missing or expired CSRF tokens."""
    return render_template('400.html', message='Your form session expired or the security token was invalid. Please go back, refresh, and try again.'), 400


@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(error):
    return render_template('500.html'), 500

# ─────────────────────────────────────────────────────────────
# 1. HOME & LANDING
# ─────────────────────────────────────────────────────────────
@app.route('/')
def index():
    db = get_db()
    today_str = datetime.now().strftime('%Y-%m-%d')

    banners = db.execute("""
        SELECT * FROM homepage_banners
        WHERE is_active = 1
          AND (start_date IS NULL OR start_date = '' OR start_date <= ?)
          AND (end_date IS NULL OR end_date = '' OR end_date >= ?)
        ORDER BY display_order ASC, banner_id DESC
    """, (today_str, today_str)).fetchall()

    announcements = db.execute("""
        SELECT * FROM announcements
        WHERE is_published = 1
          AND (start_date IS NULL OR start_date = '' OR start_date <= ?)
          AND (end_date IS NULL OR end_date = '' OR end_date >= ?)
        ORDER BY created_at DESC, announcement_id DESC
        LIMIT 6
    """, (today_str, today_str)).fetchall()

    offers = db.execute("""
        SELECT * FROM offers
        WHERE is_active = 1
          AND (start_date IS NULL OR start_date = '' OR start_date <= ?)
          AND (expiry_date IS NULL OR expiry_date = '' OR expiry_date >= ?)
        ORDER BY created_at DESC, offer_id DESC
        LIMIT 6
    """, (today_str, today_str)).fetchall()

    official_featured_products = db.execute("""
        SELECT p.*, u.name as seller_name, u.role as seller_role, c.category_name,
               (SELECT COUNT(*) FROM reviews r WHERE r.product_id = p.product_id) as review_count,
               (SELECT AVG(rating) FROM reviews r WHERE r.product_id = p.product_id) as avg_rating
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.status = 'available'
          AND (p.is_official = 1 OR u.role = 'Admin' OR p.is_featured = 1)
        ORDER BY p.is_featured DESC, p.is_official DESC, p.created_at DESC, p.product_id DESC
        LIMIT 6
    """).fetchall()

    featured_products = db.execute("""
        SELECT p.*, u.name as seller_name, u.role as seller_role, c.category_name,
               (SELECT COUNT(*) FROM reviews r WHERE r.product_id = p.product_id) as review_count,
               (SELECT AVG(rating) FROM reviews r WHERE r.product_id = p.product_id) as avg_rating
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.status = 'available' AND p.is_official = 0 AND u.role = 'Student'
        ORDER BY p.is_featured DESC, p.created_at DESC, p.product_id DESC
        LIMIT 6
    """).fetchall()

    categories = db.execute("""
        SELECT c.*, COUNT(p.product_id) as product_count
        FROM categories c
        LEFT JOIN products p ON c.category_id = p.category_id AND p.status = 'available'
        WHERE c.is_active = 1
        GROUP BY c.category_id
        ORDER BY c.category_name ASC
    """).fetchall()

    stats = {
        'total_products': db.execute("SELECT COUNT(*) as c FROM products WHERE status='available'").fetchone()['c'],
        'total_students': db.execute("SELECT COUNT(*) as c FROM users WHERE role='Student'").fetchone()['c'],
        'total_orders':   db.execute("SELECT COUNT(*) as c FROM orders").fetchone()['c'],
    }
    db.close()
    return render_template('index.html',
                           banners=banners,
                           announcements=announcements,
                           offers=offers,
                           official_featured_products=official_featured_products,
                           featured_products=featured_products,
                           categories=categories,
                           stats=stats)

# ─────────────────────────────────────────────────────────────
# 2. AUTHENTICATION & EMAIL OTP VERIFICATION
# ─────────────────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')
        phone    = request.form.get('phone', '').strip()
        # Public registration always creates Student accounts; ignore any submitted role
        role     = 'Student'

        # Validation
        if not name or not email or not password:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        db = get_db()
        existing = db.execute("SELECT user_id, is_verified FROM users WHERE email = ?", (email,)).fetchone()
        if existing and existing['is_verified']:
            db.close()
            flash('An account with this email already exists. Please log in.', 'danger')
            return redirect(url_for('login'))

        # Generate 6-digit OTP
        otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
        otp_hash = generate_password_hash(otp)
        hashed_password = generate_password_hash(password)

        # Timings: 5-minute expiration, 30-second resend cooldown
        now = datetime.now()
        expires_at = now + timedelta(minutes=5)
        resend_at = now + timedelta(seconds=30)

        # Clean any previous pending OTP for this email and insert new pending registration
        db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
        db.execute("""
            INSERT INTO email_otp (email, otp_hash, name, password_hash, phone, role, purpose, attempts, created_at, expires_at, resend_available_at)
            VALUES (?, ?, ?, ?, ?, ?, 'signup', 0, ?, ?, ?)
        """, (
            email, otp_hash, name, hashed_password, phone, role,
            now.strftime('%Y-%m-%d %H:%M:%S'),
            expires_at.strftime('%Y-%m-%d %H:%M:%S'),
            resend_at.strftime('%Y-%m-%d %H:%M:%S')
        ))
        db.commit()
        db.close()

        # Send OTP Email
        sent_ok, send_msg = send_otp_email(email, otp, name, 'signup')

        if not sent_ok:
            # Rollback pending OTP record so no dead-end OTP is left
            db = get_db()
            db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
            db.commit()
            db.close()

            # Display meaningful error and DO NOT proceed to verify page
            flash(f"Failed to send verification email: {send_msg}", 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        # Successful email dispatch
        session['pending_otp_email'] = email
        session['pending_otp_purpose'] = 'signup'
        session.pop('login_next', None)
        flash(f'A 6-digit verification code has been sent to {email}. Please check your inbox.', 'success')
        return redirect(url_for('verify_otp'))

    return render_template('register.html')

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    email = (session.get('pending_otp_email') or request.args.get('email') or '').strip().lower()
    if not email:
        flash('No pending registration found. Please register.', 'warning')
        return redirect(url_for('register'))

    db = get_db()
    pending = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()

    if not pending:
        db.close()
        session.pop('pending_otp_email', None)
        session.pop('pending_otp_purpose', None)
        flash('Verification session expired or already verified. Please register or log in.', 'warning')
        return redirect(url_for('register'))

    purpose = pending['purpose'] if 'purpose' in pending.keys() else 'signup'
    now = datetime.now()
    exp_dt = datetime.strptime(pending['expires_at'][:19], '%Y-%m-%d %H:%M:%S') if isinstance(pending['expires_at'], str) else pending['expires_at']
    resend_dt = datetime.strptime(pending['resend_available_at'][:19], '%Y-%m-%d %H:%M:%S') if isinstance(pending['resend_available_at'], str) else pending['resend_available_at']

    expires_in_sec = max(0, int((exp_dt - now).total_seconds()))
    cooldown_sec = max(0, int((resend_dt - now).total_seconds()))
    attempts_left = max(0, 5 - pending['attempts'])

    if request.method == 'POST':
        entered_otp = request.form.get('otp', '').strip()

        # Format validation
        if not entered_otp or len(entered_otp) != 6 or not entered_otp.isdigit():
            flash('Please enter a valid 6-digit verification code.', 'danger')
            db.close()
            return render_template('verify_otp.html', email=email, name=pending['name'], purpose=purpose,
                                   attempts_left=attempts_left, expires_in_sec=expires_in_sec,
                                   cooldown_sec=cooldown_sec)

        # Check maximum attempts limit (5)
        if pending['attempts'] >= 5:
            db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
            db.commit()
            db.close()
            session.pop('pending_otp_email', None)
            session.pop('pending_otp_purpose', None)
            flash('Maximum verification attempts (5) exceeded. Please register again to receive a new OTP.', 'danger')
            return redirect(url_for('register'))

        # Check 5-minute expiration
        if now > exp_dt:
            flash('Your OTP has expired (5-minute limit). Please click "Resend OTP" to receive a new code.', 'danger')
            db.close()
            return render_template('verify_otp.html', email=email, name=pending['name'], purpose=purpose,
                                   attempts_left=attempts_left, expires_in_sec=0,
                                   cooldown_sec=cooldown_sec)

        # Verify whether entered OTP matches the generated OTP
        if check_password_hash(pending['otp_hash'], entered_otp):
            if purpose == 'reset':
                db.close()
                flash('Please use the password reset page to complete resetting your password.', 'info')
                session['pending_reset_email'] = email
                return redirect(url_for('reset_password'))

            # OTP is correct! Create or verify user account within database transaction
            try:
                existing_user = db.execute("SELECT user_id FROM users WHERE email = ?", (email,)).fetchone()
                if existing_user:
                    new_uid = existing_user['user_id']
                    db.execute("""
                        UPDATE users
                        SET name = ?, password = ?, phone = ?, role = ?, is_active = 1, is_verified = 1
                        WHERE user_id = ?
                    """, (pending['name'], pending['password_hash'], pending['phone'], pending['role'], new_uid))
                else:
                    cur = db.execute("""
                        INSERT INTO users (name, email, password, phone, profile, role, is_active, is_verified)
                        VALUES (?, ?, ?, ?, 'default_avatar.png', ?, 1, 1)
                    """, (pending['name'], pending['email'], pending['password_hash'], pending['phone'], pending['role']))
                    new_uid = cur.lastrowid

                # Initialize empty Cart record for student
                db.execute("INSERT OR IGNORE INTO cart (user_id) VALUES (?)", (new_uid,))

                # Remove pending OTP
                db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
                db.commit()
            except Exception as e:
                db.rollback()
                db.close()
                flash(f'Database error creating user account: {e}', 'danger')
                return redirect(url_for('register'))

            db.close()
            session.pop('pending_otp_email', None)
            session.pop('pending_otp_purpose', None)
            flash('Email verified successfully! Your account has been created. Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            # Incorrect OTP attempt
            new_attempts = pending['attempts'] + 1
            remaining = 5 - new_attempts
            if remaining <= 0:
                db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
                db.commit()
                db.close()
                session.pop('pending_otp_email', None)
                session.pop('pending_otp_purpose', None)
                flash('Incorrect OTP. Maximum verification attempts (5) exceeded. Please register again.', 'danger')
                return redirect(url_for('register'))
            else:
                db.execute("UPDATE email_otp SET attempts = ? WHERE email = ?", (new_attempts, email))
                db.commit()
                db.close()
                flash(f'Incorrect verification code. You have {remaining} attempt(s) remaining.', 'danger')
                return redirect(url_for('verify_otp'))

    db.close()
    return render_template('verify_otp.html', email=email, name=pending['name'], purpose=purpose,
                           attempts_left=attempts_left, expires_in_sec=expires_in_sec,
                           cooldown_sec=cooldown_sec)

@app.route('/resend-otp', methods=['POST'])
def resend_otp():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    email = (session.get('pending_otp_email') or request.form.get('email') or '').strip().lower()
    if not email:
        flash('No pending registration found. Please register.', 'warning')
        return redirect(url_for('register'))

    db = get_db()
    pending = db.execute("SELECT * FROM email_otp WHERE email = ?", (email,)).fetchone()

    if not pending:
        db.close()
        session.pop('pending_otp_email', None)
        session.pop('pending_otp_purpose', None)
        flash('No pending registration found or session expired. Please register again.', 'warning')
        return redirect(url_for('register'))

    purpose = pending['purpose'] if 'purpose' in pending.keys() else 'signup'
    now = datetime.now()
    resend_dt = datetime.strptime(pending['resend_available_at'][:19], '%Y-%m-%d %H:%M:%S') if isinstance(pending['resend_available_at'], str) else pending['resend_available_at']

    # Enforce 30-second cooldown
    if now < resend_dt:
        wait_sec = max(1, int((resend_dt - now).total_seconds()))
        db.close()
        flash(f'Please wait {wait_sec} seconds before requesting a new OTP.', 'warning')
        return redirect(url_for('verify_otp'))

    # Generate new 6-digit OTP and deliver BEFORE overwriting existing pending OTP/cooldown
    new_otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
    student_name = pending['name']
    db.close()

    sent_ok, send_msg = send_otp_email(email, new_otp, student_name, purpose)
    if not sent_ok:
        flash(f'Failed to send verification code: {send_msg}', 'danger')
        return redirect(url_for('verify_otp'))

    new_otp_hash = generate_password_hash(new_otp)
    new_expires_at = now + timedelta(minutes=5)
    new_resend_at = now + timedelta(seconds=30)

    db = get_db()
    db.execute("""
        UPDATE email_otp
        SET otp_hash = ?, attempts = 0, expires_at = ?, resend_available_at = ?
        WHERE email = ?
    """, (
        new_otp_hash,
        new_expires_at.strftime('%Y-%m-%d %H:%M:%S'),
        new_resend_at.strftime('%Y-%m-%d %H:%M:%S'),
        email
    ))
    db.commit()
    db.close()

    flash(f'A fresh 6-digit verification code has been sent to {email}.', 'success')
    return redirect(url_for('verify_otp'))


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Initiate email OTP-based password reset without revealing email registration."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        if not email or not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            flash('Please enter a valid email address.', 'danger')
            return render_template('forgot_password.html', email=email)

        now = datetime.now()
        db = get_db()
        user = db.execute(
            "SELECT user_id, name, email, phone, role, is_active, is_verified FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if user and user['is_active'] and user['is_verified']:
            otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
            expires_at = now + timedelta(minutes=5)
            resend_at = now + timedelta(seconds=30)
            db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
            db.execute("""
                INSERT INTO email_otp
                    (email, otp_hash, name, password_hash, phone, role, purpose, attempts, created_at, expires_at, resend_available_at)
                VALUES (?, ?, ?, ?, ?, ?, 'reset', 0, ?, ?, ?)
            """, (
                email,
                generate_password_hash(otp),
                user['name'],
                generate_password_hash(secrets.token_hex(16)),
                user['phone'],
                user['role'],
                now.strftime('%Y-%m-%d %H:%M:%S'),
                expires_at.strftime('%Y-%m-%d %H:%M:%S'),
                resend_at.strftime('%Y-%m-%d %H:%M:%S'),
            ))
            db.commit()
            db.close()

            sent_ok, _ = send_otp_email(email, otp, user['name'], 'reset')
            if not sent_ok:
                db = get_db()
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,))
                db.commit()
                db.close()
        else:
            db.close()

        # Store uniform timing metadata in session so unregistered emails behave identically
        session['pending_reset_email'] = email
        session['reset_expires_at'] = (now + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
        session['reset_resend_at'] = (now + timedelta(seconds=30)).strftime('%Y-%m-%d %H:%M:%S')
        flash('If an account exists for that email address, a 6-digit password reset code has been sent.', 'info')
        return redirect(url_for('reset_password'))

    return render_template('forgot_password.html')


@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Verify password reset OTP and update password securely."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    email = session.get('pending_reset_email')
    if not email:
        flash('Please enter your email address to request a password reset code.', 'warning')
        return redirect(url_for('forgot_password'))

    now = datetime.now()
    db = get_db()
    pending = db.execute("SELECT * FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,)).fetchone()

    def _calc_timers():
        exp_str = pending['expires_at'][:19] if pending else session.get('reset_expires_at', '')
        res_str = pending['resend_available_at'][:19] if pending else session.get('reset_resend_at', '')
        try:
            exp_dt = datetime.strptime(exp_str, '%Y-%m-%d %H:%M:%S')
            exp_sec = max(0, int((exp_dt - now).total_seconds()))
        except ValueError:
            exp_sec = 0
        try:
            res_dt = datetime.strptime(res_str, '%Y-%m-%d %H:%M:%S')
            cool_sec = max(0, int((res_dt - now).total_seconds()))
        except ValueError:
            cool_sec = 0
        return exp_sec, cool_sec

    expires_in_sec, cooldown_sec = _calc_timers()
    attempts_left = max(0, 5 - pending['attempts']) if pending else 5

    if request.method == 'POST':
        entered_otp = request.form.get('otp', '').strip()
        new_pwd = request.form.get('new_password', '')
        confirm_pwd = request.form.get('confirm_password', '')

        if not entered_otp or len(entered_otp) != 6 or not entered_otp.isdigit():
            db.close()
            flash('Please enter a valid 6-digit verification code.', 'danger')
            return render_template('reset_password.html', email=email, expires_in_sec=expires_in_sec,
                                   cooldown_sec=cooldown_sec, attempts_left=attempts_left)

        if len(new_pwd) < 6:
            db.close()
            flash('New password must be at least 6 characters long.', 'danger')
            return render_template('reset_password.html', email=email, expires_in_sec=expires_in_sec,
                                   cooldown_sec=cooldown_sec, attempts_left=attempts_left)

        if new_pwd != confirm_pwd:
            db.close()
            flash('New passwords do not match.', 'danger')
            return render_template('reset_password.html', email=email, expires_in_sec=expires_in_sec,
                                   cooldown_sec=cooldown_sec, attempts_left=attempts_left)

        if not pending:
            db.close()
            flash('Invalid or expired verification code. Please check your code or request a new one.', 'danger')
            return render_template('reset_password.html', email=email, expires_in_sec=expires_in_sec,
                                   cooldown_sec=cooldown_sec, attempts_left=attempts_left)

        if pending['attempts'] >= 5:
            db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,))
            db.commit()
            db.close()
            session.pop('pending_reset_email', None)
            session.pop('reset_expires_at', None)
            session.pop('reset_resend_at', None)
            flash('Maximum verification attempts (5) exceeded. Please request a new password reset.', 'danger')
            return redirect(url_for('forgot_password'))

        exp_dt = datetime.strptime(pending['expires_at'][:19], '%Y-%m-%d %H:%M:%S')
        if now > exp_dt:
            db.close()
            flash('Your reset OTP has expired (5-minute limit). Please click "Resend Code" for a new one.', 'danger')
            return render_template('reset_password.html', email=email, expires_in_sec=0,
                                   cooldown_sec=cooldown_sec, attempts_left=attempts_left)

        if check_password_hash(pending['otp_hash'], entered_otp):
            user = db.execute("SELECT user_id, is_active FROM users WHERE email = ?", (email,)).fetchone()
            if not user or not user['is_active']:
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,))
                db.commit()
                db.close()
                session.pop('pending_reset_email', None)
                session.pop('reset_expires_at', None)
                session.pop('reset_resend_at', None)
                flash('Invalid or expired verification code. Please check your code or request a new one.', 'danger')
                return redirect(url_for('forgot_password'))

            new_hash = generate_password_hash(new_pwd)
            db.execute("UPDATE users SET password = ? WHERE user_id = ?", (new_hash, user['user_id']))
            db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,))
            db.commit()
            db.close()

            session.pop('pending_reset_email', None)
            session.pop('reset_expires_at', None)
            session.pop('reset_resend_at', None)
            flash('Your password has been reset successfully. Please log in with your new password.', 'success')
            return redirect(url_for('login'))

        new_attempts = pending['attempts'] + 1
        remaining = 5 - new_attempts
        if remaining <= 0:
            db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'reset'", (email,))
            db.commit()
            db.close()
            session.pop('pending_reset_email', None)
            session.pop('reset_expires_at', None)
            session.pop('reset_resend_at', None)
            flash('Incorrect OTP. Maximum verification attempts (5) exceeded. Please request a new password reset.', 'danger')
            return redirect(url_for('forgot_password'))

        db.execute("UPDATE email_otp SET attempts = ? WHERE email = ? AND purpose = 'reset'", (new_attempts, email))
        db.commit()
        db.close()
        flash(f'Incorrect verification code. You have {remaining} attempt(s) remaining.', 'danger')
        return redirect(url_for('reset_password'))

    db.close()
    return render_template('reset_password.html', email=email, expires_in_sec=expires_in_sec,
                           cooldown_sec=cooldown_sec, attempts_left=attempts_left)


@app.route('/resend-reset-otp', methods=['POST'])
def resend_reset_otp():
    """Resend password reset OTP with cooldown and anti-enumeration response."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    email = session.get('pending_reset_email')
    if not email:
        flash('Please enter your email address first.', 'warning')
        return redirect(url_for('forgot_password'))

    now = datetime.now()
    res_str = session.get('reset_resend_at', '')
    if res_str:
        try:
            res_dt = datetime.strptime(res_str[:19], '%Y-%m-%d %H:%M:%S')
            if now < res_dt:
                wait_sec = max(1, int((res_dt - now).total_seconds()))
                flash(f'Please wait {wait_sec} seconds before requesting a new code.', 'warning')
                return redirect(url_for('reset_password'))
        except ValueError:
            pass

    db = get_db()
    user = db.execute(
        "SELECT user_id, name, phone, role, is_active, is_verified FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if user and user['is_active'] and user['is_verified']:
        new_otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
        sent_ok, _ = send_otp_email(email, new_otp, user['name'], 'reset')
        if sent_ok:
            new_exp = now + timedelta(minutes=5)
            new_res = now + timedelta(seconds=30)
            db.execute("DELETE FROM email_otp WHERE email = ?", (email,))
            db.execute("""
                INSERT INTO email_otp
                    (email, otp_hash, name, password_hash, phone, role, purpose, attempts, created_at, expires_at, resend_available_at)
                VALUES (?, ?, ?, ?, ?, ?, 'reset', 0, ?, ?, ?)
            """, (
                email,
                generate_password_hash(new_otp),
                user['name'],
                generate_password_hash(secrets.token_hex(16)),
                user['phone'],
                user['role'],
                now.strftime('%Y-%m-%d %H:%M:%S'),
                new_exp.strftime('%Y-%m-%d %H:%M:%S'),
                new_res.strftime('%Y-%m-%d %H:%M:%S'),
            ))
            db.commit()
    db.close()

    session['reset_expires_at'] = (now + timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
    session['reset_resend_at'] = (now + timedelta(seconds=30)).strftime('%Y-%m-%d %H:%M:%S')
    flash('If an account exists for that email address, a fresh reset code has been sent.', 'info')
    return redirect(url_for('reset_password'))

def _find_user_for_login(db, identifier, password):
    """Find a user matching email or mobile number whose password verifies."""
    raw = (identifier or '').strip()
    if not raw or not password:
        return None
    if '@' in raw:
        user = db.execute("SELECT * FROM users WHERE LOWER(email) = ?", (raw.lower(),)).fetchone()
        if user and check_password_hash(user['password'], password):
            return user
        return None

    digits = re.sub(r'\D', '', raw)
    if len(digits) < 7:
        return None
    rows = db.execute("SELECT * FROM users WHERE phone IS NOT NULL AND TRIM(phone) != ''").fetchall()
    for row in rows:
        phone_val = (row['phone'] or '').strip()
        row_digits = re.sub(r'\D', '', phone_val)
        matched_phone = (
            phone_val == raw
            or row_digits == digits
            or (len(row_digits) >= 10 and len(digits) >= 10 and row_digits[-10:] == digits[-10:])
        )
        if matched_phone and check_password_hash(row['password'], password):
            return row
    return None


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        if session.get('role') == 'Admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        identifier = (request.form.get('email') or request.form.get('identifier') or '').strip()
        password = request.form.get('password', '')
        next_url = request.args.get('next')

        if not identifier or not password:
            flash('Please enter both email/mobile number and password.', 'warning')
            return render_template('login.html')

        db = get_db()
        user = _find_user_for_login(db, identifier, password)

        if user:
            if not user['is_active']:
                db.close()
                flash('Your account has been deactivated. Please contact administrator.', 'danger')
                return redirect(url_for('login'))

            # Unverified accounts cannot log in until registration OTP is verified
            if 'is_verified' in user.keys() and not user['is_verified']:
                pending = db.execute("SELECT email FROM email_otp WHERE email = ?", (user['email'],)).fetchone()
                db.close()
                if pending:
                    flash('Your email address has not been verified yet. Please complete email verification.', 'warning')
                    session['pending_otp_email'] = user['email']
                    session['pending_otp_purpose'] = 'signup'
                    return redirect(url_for('verify_otp'))
                flash('Your email address has not been verified yet. Please register again to receive a verification OTP.', 'warning')
                return redirect(url_for('register'))

            db.close()
            session.pop('pending_otp_email', None)
            session.pop('pending_otp_purpose', None)
            session.pop('login_next', None)
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            session['profile'] = user['profile']
            flash(f'Welcome back, {user["name"]}!', 'success')

            safe_next = _safe_next_url(next_url)
            if safe_next:
                return redirect(safe_next)
            if user['role'] == 'Admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            db.close()
            flash('Invalid email/mobile number or password. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

# ─────────────────────────────────────────────────────────────
# 3. BUY PRODUCT BRANCH (System Flow Diagram)
# ─────────────────────────────────────────────────────────────
@app.route('/products')
def products():
    """Search, filter, and paginate products (Buy Product branch)."""
    db = get_db()
    categories = db.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY category_name ASC").fetchall()

    search      = request.args.get('search', '').strip()
    cat_id      = request.args.get('category', '').strip()
    condition   = request.args.get('condition', '').strip()
    seller_type = request.args.get('seller_type', '').strip()
    min_price   = request.args.get('min_price', '').strip()
    max_price   = request.args.get('max_price', '').strip()
    sort_by     = request.args.get('sort', 'newest')
    per_page    = 9

    where_sql = """
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.status = 'available'
    """
    params = []

    if search:
        where_sql += " AND (p.product_name LIKE ? OR p.description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    if cat_id and cat_id.isdigit():
        where_sql += " AND p.category_id = ?"
        params.append(int(cat_id))

    if condition:
        where_sql += " AND p.condition = ?"
        params.append(condition)

    if seller_type == 'official':
        where_sql += " AND (p.is_official = 1 OR u.role = 'Admin')"
    elif seller_type == 'student':
        where_sql += " AND p.is_official = 0 AND u.role = 'Student'"

    if min_price:
        try:
            where_sql += " AND p.price >= ?"
            params.append(float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            where_sql += " AND p.price <= ?"
            params.append(float(max_price))
        except ValueError:
            pass

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    if sort_by == 'price_asc':
        order_sql = " ORDER BY p.price ASC, p.product_id DESC"
    elif sort_by == 'price_desc':
        order_sql = " ORDER BY p.price DESC, p.product_id DESC"
    else:
        order_sql = " ORDER BY p.is_featured DESC, p.created_at DESC, p.product_id DESC"

    prods = db.execute(
        f"""
        SELECT p.*, u.name as seller_name, u.role as seller_role, c.category_name,
               (SELECT COUNT(*) FROM reviews r WHERE r.product_id = p.product_id) as review_count,
               (SELECT AVG(rating) FROM reviews r WHERE r.product_id = p.product_id) as avg_rating
        {where_sql}
        {order_sql}
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()

    return render_template(
        'products.html',
        products=prods,
        categories=categories,
        search=search,
        selected_cat=cat_id,
        selected_condition=condition,
        selected_seller_type=seller_type,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
    )


@app.route('/product/<int:pid>')
def product_detail(pid):
    """View product details, gallery, and verified buyer reviews."""
    db = get_db()
    product = db.execute("""
        SELECT p.*, u.name as seller_name, u.email as seller_email, u.phone as seller_phone,
               u.profile as seller_profile, u.role as seller_role, c.category_name
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.product_id = ?
    """, (pid,)).fetchone()

    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))

    gallery = db.execute(
        "SELECT * FROM product_images WHERE product_id = ? ORDER BY is_primary DESC, image_id ASC",
        (pid,)
    ).fetchall()
    if not gallery:
        gallery = [{'filename': product['image'] or 'default_product.png', 'is_primary': 1}]

    # Direct Reviews connected to User and Product
    reviews = db.execute("""
        SELECT r.*, u.name as reviewer_name, u.profile as reviewer_profile
        FROM reviews r
        JOIN users u ON r.user_id = u.user_id
        WHERE r.product_id = ?
        ORDER BY r.review_date DESC
    """, (pid,)).fetchall()

    avg_rating_row = db.execute(
        "SELECT AVG(rating) as avg_r, COUNT(*) as cnt FROM reviews WHERE product_id = ?",
        (pid,)
    ).fetchone()

    in_wishlist = False
    can_review = False
    already_reviewed = False
    already_reported = False
    if 'user_id' in session:
        uid = session['user_id']
        w = db.execute(
            "SELECT wishlist_id FROM wishlist WHERE user_id = ? AND product_id = ?",
            (uid, pid)
        ).fetchone()
        in_wishlist = bool(w)

        if uid != product['seller_id']:
            already_reviewed = bool(db.execute(
                "SELECT review_id FROM reviews WHERE user_id = ? AND product_id = ?",
                (uid, pid)
            ).fetchone())
            has_eligible_order = bool(db.execute("""
                SELECT 1
                FROM orders o
                JOIN order_items oi ON o.order_id = oi.order_id
                WHERE o.buyer_id = ? AND oi.product_id = ? AND o.status IN ('Confirmed', 'In Progress', 'Delivered')
                LIMIT 1
            """, (uid, pid)).fetchone())
            can_review = has_eligible_order and not already_reviewed
            already_reported = bool(db.execute(
                "SELECT report_id FROM product_reports WHERE product_id = ? AND reporter_id = ? AND status IN ('Pending', 'Reviewed')",
                (pid, uid)
            ).fetchone())

    related = db.execute("""
        SELECT p.*, c.category_name
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.category_id = ? AND p.product_id != ? AND p.status = 'available'
        LIMIT 3
    """, (product['category_id'], pid)).fetchall()

    db.close()
    return render_template(
        'product_detail.html',
        product=product,
        gallery=gallery,
        reviews=reviews,
        avg_rating=avg_rating_row['avg_r'] or 0,
        review_count=avg_rating_row['cnt'] or 0,
        in_wishlist=in_wishlist,
        can_review=can_review,
        already_reviewed=already_reviewed,
        already_reported=already_reported,
        report_reasons=ALLOWED_REPORT_REASONS,
        related=related
    )


@app.route('/product/<int:pid>/report', methods=['POST'])
@login_required
def report_product(pid):
    """Allow logged-in students to report suspicious, fake, or inappropriate listings."""
    uid = session['user_id']
    reason = request.form.get('reason', '').strip()
    description = request.form.get('description', '').strip()

    if reason not in ALLOWED_REPORT_REASONS:
        flash('Please select a valid reason for reporting this listing.', 'danger')
        return redirect(url_for('product_detail', pid=pid))

    if len(description) > 1000:
        flash('Report description cannot exceed 1000 characters.', 'danger')
        return redirect(url_for('product_detail', pid=pid))

    if reason == 'Other' and not description:
        flash('Please describe the issue when selecting "Other".', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    db = get_db()
    product = db.execute("SELECT product_id, seller_id FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not product:
        db.close()
        flash('Product listing not found.', 'danger')
        return redirect(url_for('products'))

    if product['seller_id'] == uid:
        db.close()
        flash('You cannot report your own product listing.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    existing = db.execute(
        "SELECT report_id FROM product_reports WHERE product_id = ? AND reporter_id = ? AND status IN ('Pending', 'Reviewed')",
        (pid, uid)
    ).fetchone()
    if existing:
        db.close()
        flash('You have already submitted an active report for this listing. An admin will review it shortly.', 'info')
        return redirect(url_for('product_detail', pid=pid))

    try:
        db.execute("""
            INSERT INTO product_reports (product_id, reporter_id, reason, description, status)
            VALUES (?, ?, ?, ?, 'Pending')
        """, (pid, uid, reason, description or None))
        db.commit()
    except sqlite3.IntegrityError:
        db.rollback()
        db.close()
        flash('You have already submitted an active report for this listing.', 'info')
        return redirect(url_for('product_detail', pid=pid))

    db.close()
    flash('Thank you. Your report has been submitted to campus administrators for review.', 'success')
    return redirect(url_for('product_detail', pid=pid))


# ─────────────────────────────────────────────────────────────
# 4. CART & CART_ITEM (Separate Tables)
# ─────────────────────────────────────────────────────────────
@app.route('/cart')
@login_required
def cart():
    """View Cart items."""
    db = get_db()
    uid = session['user_id']
    user_cart = get_or_create_cart(db, uid)

    items = db.execute("""
        SELECT ci.cart_item_id, ci.quantity, ci.added_at,
               p.product_id, p.product_name, p.price, p.condition, p.image, p.status,
               u.name as seller_name, c.category_name
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.product_id
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE ci.cart_id = ?
        ORDER BY ci.added_at DESC
    """, (user_cart['cart_id'],)).fetchall()

    subtotal = sum(item['price'] * item['quantity'] for item in items)
    has_unavailable = any(item['status'] != 'available' for item in items)
    db.close()
    return render_template('cart.html', items=items, subtotal=subtotal, total=subtotal, has_unavailable=has_unavailable)


@app.route('/cart/add/<int:pid>', methods=['POST'])
@login_required
def add_to_cart(pid):
    """Add a product to Cart -> Cart_Item."""
    db = get_db()
    uid = session['user_id']

    product = db.execute("SELECT * FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))

    if product['seller_id'] == uid:
        db.close()
        flash('You cannot add your own listed product to your cart.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    if product['status'] != 'available':
        db.close()
        flash('Sorry, this product is currently sold out.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    user_cart = get_or_create_cart(db, uid)
    cart_id = user_cart['cart_id']

    existing_item = db.execute("""
        SELECT * FROM cart_items WHERE cart_id = ? AND product_id = ?
    """, (cart_id, pid)).fetchone()

    try:
        quantity = int(request.form.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    if quantity < 1:
        quantity = 1

    if existing_item:
        db.execute("""
            UPDATE cart_items SET quantity = quantity + ? WHERE cart_item_id = ?
        """, (quantity, existing_item['cart_item_id']))
    else:
        db.execute("""
            INSERT INTO cart_items (cart_id, product_id, quantity)
            VALUES (?, ?, ?)
        """, (cart_id, pid, quantity))

    db.commit()
    db.close()
    flash(f'"{product["product_name"]}" added to your cart!', 'success')
    return redirect(_safe_next_url(request.referrer) or url_for('cart'))


@app.route('/cart/update/<int:item_id>', methods=['POST'])
@login_required
def update_cart_item(item_id):
    """Update item quantity in Cart_Item."""
    action = request.form.get('action')
    db = get_db()
    uid = session['user_id']
    user_cart = get_or_create_cart(db, uid)

    item = db.execute("""
        SELECT * FROM cart_items WHERE cart_item_id = ? AND cart_id = ?
    """, (item_id, user_cart['cart_id'])).fetchone()

    if not item:
        db.close()
        flash('Cart item not found.', 'danger')
        return redirect(url_for('cart'))

    if action == 'increase':
        db.execute("UPDATE cart_items SET quantity = quantity + 1 WHERE cart_item_id = ?", (item_id,))
    elif action == 'decrease':
        if item['quantity'] > 1:
            db.execute("UPDATE cart_items SET quantity = quantity - 1 WHERE cart_item_id = ?", (item_id,))
        else:
            db.execute("DELETE FROM cart_items WHERE cart_item_id = ?", (item_id,))
    db.commit()
    db.close()
    return redirect(url_for('cart'))


@app.route('/cart/remove/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(item_id):
    """Remove item from Cart_Item table."""
    db = get_db()
    uid = session['user_id']
    user_cart = get_or_create_cart(db, uid)

    db.execute("""
        DELETE FROM cart_items WHERE cart_item_id = ? AND cart_id = ?
    """, (item_id, user_cart['cart_id']))
    db.commit()
    db.close()
    flash('Item removed from cart.', 'info')
    return redirect(url_for('cart'))


@app.route('/cart/clear', methods=['POST'])
@login_required
def clear_cart():
    """Clears all items for the user's cart."""
    db = get_db()
    uid = session['user_id']
    user_cart = get_or_create_cart(db, uid)
    db.execute("DELETE FROM cart_items WHERE cart_id = ?", (user_cart['cart_id'],))
    db.commit()
    db.close()
    flash('Your cart has been cleared.', 'info')
    return redirect(url_for('cart'))


# ─────────────────────────────────────────────────────────────
# 5. CHECKOUT & PAYMENT & ORDERS (Order + Order_Item + Payment)
# ─────────────────────────────────────────────────────────────
def _has_active_purchase_order(db, pid):
    """Return True if product belongs to any active or completed (non-cancelled) order."""
    row = db.execute("""
        SELECT 1
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE oi.product_id = ? AND o.status IN ('Confirmed', 'In Progress', 'Delivered')
        LIMIT 1
    """, (pid,)).fetchone()
    return row is not None


def _restore_products_for_cancelled_order(db, order_id):
    """Restore products in a cancelled order to 'available' only if no other active order holds them."""
    items = db.execute("SELECT DISTINCT product_id FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
    for row in items:
        pid = row['product_id']
        if not _has_active_purchase_order(db, pid):
            db.execute("UPDATE products SET status = 'available' WHERE product_id = ? AND status = 'sold'", (pid,))


@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout & Simulated Demo Payment System."""
    db = get_db()
    uid = session['user_id']
    user_cart = get_or_create_cart(db, uid)

    items = db.execute("""
        SELECT ci.cart_item_id, ci.quantity, p.product_id, p.product_name, p.price, p.condition, p.image, p.status, p.seller_id,
               u.name as seller_name
        FROM cart_items ci
        JOIN products p ON ci.product_id = p.product_id
        JOIN users u ON p.seller_id = u.user_id
        WHERE ci.cart_id = ?
        ORDER BY ci.added_at DESC
    """, (user_cart['cart_id'],)).fetchall()

    if not items:
        db.close()
        flash('Your cart is empty. Add items before checking out.', 'warning')
        return redirect(url_for('products'))

    unavailable = [i['product_name'] for i in items if i['status'] != 'available' or i['seller_id'] == uid]
    if unavailable and request.method == 'GET':
        db.close()
        flash(f"Some items in your cart are no longer available: {', '.join(unavailable)}. Please remove them first.", 'danger')
        return redirect(url_for('cart'))

    total_amount = sum(i['price'] * i['quantity'] for i in items)

    meetup_locations = _get_active_meetup_locations(db)
    allowed_meetup_names = {loc['location_name'] for loc in meetup_locations}

    if request.method == 'POST':
        submitted_nonce = request.form.get('checkout_nonce', '').strip()
        expected_nonce = session.get('checkout_nonce')
        if submitted_nonce and submitted_nonce != expected_nonce:
            db.close()
            flash('This payment form was already submitted or expired. Please review your orders or try again.', 'warning')
            return redirect(url_for('orders'))

        meetup_point = request.form.get('meetup_point', '').strip()
        delivery_note = request.form.get('delivery_note', '').strip()
        simulate_outcome = request.form.get('simulate_outcome', 'success').strip().lower()
        if simulate_outcome not in ('success', 'failed'):
            simulate_outcome = 'success'

        def _render_checkout_error(msg):
            nonce = secrets.token_hex(16)
            session['checkout_nonce'] = nonce
            flash(msg, 'danger')
            return render_template(
                'checkout.html',
                items=items,
                total_amount=total_amount,
                checkout_nonce=nonce,
                meetup_locations=meetup_locations,
                demo_banks=sorted(DEMO_BANKS),
                demo_wallets=sorted(DEMO_WALLETS),
                demo_upi_apps=['Google Pay', 'PhonePe', 'Paytm', 'Other UPI (Demo)'],
            )

        if not meetup_point or len(meetup_point) > 150 or meetup_point not in allowed_meetup_names:
            db.close()
            return _render_checkout_error('Please choose a valid campus meetup point.')

        if len(delivery_note) > 500:
            db.close()
            return _render_checkout_error('Delivery note must be 500 characters or fewer.')

        payment_method, pay_err = _resolve_demo_payment_method(request.form)
        if pay_err:
            db.close()
            return _render_checkout_error(pay_err)

        payment_mode = 'Simulated Demo'
        tx_id = _generate_transaction_id()

        # Simulated payment failure: record attempt, DO NOT create order, DO NOT clear cart, DO NOT mark sold
        if simulate_outcome == 'failed':
            try:
                db.execute("BEGIN IMMEDIATE")
                locked_items = db.execute("""
                    SELECT ci.quantity, p.price, p.status, p.seller_id, p.product_name
                    FROM cart_items ci
                    JOIN products p ON ci.product_id = p.product_id
                    WHERE ci.cart_id = ?
                """, (user_cart['cart_id'],)).fetchall()

                if not locked_items:
                    db.rollback()
                    db.close()
                    flash('Your cart is empty.', 'warning')
                    return redirect(url_for('products'))

                locked_total = sum(i['price'] * i['quantity'] for i in locked_items)
                failure_reason = f"Simulated {payment_method} decline (Demo Test Failure)."

                db.execute("""
                    INSERT INTO payments
                        (order_id, user_id, transaction_id, amount, payment_method, payment_mode, failure_reason, status)
                    VALUES (NULL, ?, ?, ?, ?, ?, ?, 'Failed')
                """, (uid, tx_id, locked_total, payment_method, payment_mode, failure_reason))
                db.commit()
            except Exception:
                db.rollback()
                db.close()
                app.logger.exception("Demo failed payment recording error")
                flash('Could not record demo payment attempt. Please try again.', 'danger')
                return redirect(url_for('cart'))

            session.pop('checkout_nonce', None)
            db.close()
            return redirect(url_for('payment_failed', tx_id=tx_id))

        # Transactional successful checkout with immediate write lock
        try:
            db.execute("BEGIN IMMEDIATE")

            locked_items = db.execute("""
                SELECT ci.cart_item_id, ci.quantity, p.product_id, p.product_name, p.price, p.status, p.seller_id
                FROM cart_items ci
                JOIN products p ON ci.product_id = p.product_id
                WHERE ci.cart_id = ?
            """, (user_cart['cart_id'],)).fetchall()

            if not locked_items:
                db.rollback()
                db.close()
                flash('Your cart is empty.', 'warning')
                return redirect(url_for('products'))

            sold_or_invalid = [
                i['product_name'] for i in locked_items
                if i['status'] != 'available' or i['seller_id'] == uid
            ]
            if sold_or_invalid:
                db.rollback()
                db.close()
                flash(
                    f"Cannot complete checkout because item(s) are no longer available: {', '.join(sold_or_invalid)}.",
                    'danger'
                )
                return redirect(url_for('cart'))

            locked_total = sum(i['price'] * i['quantity'] for i in locked_items)

            # 1. Create Order with meetup_point & delivery_note
            cur = db.execute("""
                INSERT INTO orders (buyer_id, total_amount, meetup_point, delivery_note, status)
                VALUES (?, ?, ?, ?, 'Confirmed')
            """, (uid, locked_total, meetup_point, delivery_note))
            order_id = cur.lastrowid

            # 2. Create Order_Items & atomically claim each Product as 'sold'
            for i in locked_items:
                upd = db.execute(
                    "UPDATE products SET status = 'sold' WHERE product_id = ? AND status = 'available'",
                    (i['product_id'],)
                )
                if upd.rowcount != 1:
                    raise ValueError(f"Product '{i['product_name']}' was just purchased by another student.")

                db.execute("""
                    INSERT INTO order_items (order_id, product_id, quantity, price_at_purchase)
                    VALUES (?, ?, ?, ?)
                """, (order_id, i['product_id'], i['quantity'], i['price']))

            # 3. Create Payment connected directly to Order & User
            db.execute("""
                INSERT INTO payments
                    (order_id, user_id, transaction_id, amount, payment_method, payment_mode, status)
                VALUES (?, ?, ?, ?, ?, ?, 'Completed')
            """, (order_id, uid, tx_id, locked_total, payment_method, payment_mode))

            # 4. Clear user's Cart_Items
            db.execute("DELETE FROM cart_items WHERE cart_id = ?", (user_cart['cart_id'],))
            db.commit()
        except ValueError as ve:
            db.rollback()
            db.close()
            flash(str(ve), 'danger')
            return redirect(url_for('cart'))
        except Exception:
            db.rollback()
            db.close()
            app.logger.exception("Checkout database error")
            flash('Could not complete checkout due to a database error. Please try again.', 'danger')
            return redirect(url_for('cart'))

        session.pop('checkout_nonce', None)
        db.close()
        flash(f'Payment successful! Order #{order_id} confirmed (Transaction ID: {tx_id}).', 'success')
        return redirect(url_for('payment_success', tx_id=tx_id))

    checkout_nonce = secrets.token_hex(16)
    session['checkout_nonce'] = checkout_nonce
    db.close()
    return render_template(
        'checkout.html',
        items=items,
        total_amount=total_amount,
        checkout_nonce=checkout_nonce,
        meetup_locations=meetup_locations,
        demo_banks=sorted(DEMO_BANKS),
        demo_wallets=sorted(DEMO_WALLETS),
        demo_upi_apps=['Google Pay', 'PhonePe', 'Paytm', 'Other UPI (Demo)'],
    )


@app.route('/payment/success/<string:tx_id>')
@login_required
def payment_success(tx_id):
    """Display the Payment Success page for an authorized student's completed demo payment."""
    db = get_db()
    uid = session['user_id']
    role = session.get('role')

    payment = db.execute("SELECT * FROM payments WHERE transaction_id = ?", (tx_id,)).fetchone()
    if not payment or not payment['order_id']:
        db.close()
        flash('Payment record not found.', 'danger')
        return redirect(url_for('orders'))

    order = db.execute("""
        SELECT o.*, u.name as buyer_name, u.email as buyer_email, u.phone as buyer_phone
        FROM orders o
        JOIN users u ON o.buyer_id = u.user_id
        WHERE o.order_id = ?
    """, (payment['order_id'],)).fetchone()

    owner_id = payment['user_id'] if payment['user_id'] is not None else (order['buyer_id'] if order else None)
    if owner_id != uid and role != 'Admin':
        db.close()
        flash('You do not have permission to view this payment record.', 'danger')
        return redirect(url_for('orders'))

    if payment['status'] == 'Failed':
        db.close()
        return redirect(url_for('payment_failed', tx_id=tx_id))

    items = db.execute("""
        SELECT oi.*, p.product_name, p.image, p.condition, c.category_name, u.name as seller_name
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        JOIN users u ON p.seller_id = u.user_id
        WHERE oi.order_id = ?
    """, (order['order_id'],)).fetchall()

    db.close()
    return render_template('payment_success.html', payment=payment, order=order, items=items)


@app.route('/payment/failed/<string:tx_id>')
@login_required
def payment_failed(tx_id):
    """Display the Payment Failed page for an authorized student's failed demo payment."""
    db = get_db()
    uid = session['user_id']
    role = session.get('role')

    payment = db.execute("SELECT * FROM payments WHERE transaction_id = ?", (tx_id,)).fetchone()
    if not payment:
        db.close()
        flash('Payment record not found.', 'danger')
        return redirect(url_for('cart'))

    if payment['user_id'] != uid and role != 'Admin':
        db.close()
        flash('You do not have permission to view this payment record.', 'danger')
        return redirect(url_for('orders'))

    if payment['status'] != 'Failed' and payment['order_id']:
        db.close()
        return redirect(url_for('payment_success', tx_id=tx_id))

    db.close()
    return render_template('payment_failed.html', payment=payment)


@app.route('/orders')
@login_required
def orders():
    """List orders placed by the student."""
    db = get_db()
    uid = session['user_id']
    user_orders = db.execute("""
        SELECT o.*, p.payment_method, p.payment_mode, p.transaction_id, p.status as payment_status,
               (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.order_id) as total_items
        FROM orders o
        LEFT JOIN payments p ON o.order_id = p.order_id
        WHERE o.buyer_id = ?
        ORDER BY o.order_date DESC
    """, (uid,)).fetchall()
    db.close()
    return render_template('orders.html', orders=user_orders)


@app.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    """View receipt and items for a specific order."""
    db = get_db()
    uid = session['user_id']
    role = session.get('role')

    order = db.execute("""
        SELECT o.*, u.name as buyer_name, u.email as buyer_email, u.phone as buyer_phone
        FROM orders o
        JOIN users u ON o.buyer_id = u.user_id
        WHERE o.order_id = ?
    """, (order_id,)).fetchone()

    if not order:
        db.close()
        flash('Order not found.', 'danger')
        return redirect(url_for('orders'))

    # Access control: Buyer or Admin only
    if order['buyer_id'] != uid and role != 'Admin':
        db.close()
        flash('You do not have permission to view this order.', 'danger')
        return redirect(url_for('orders'))

    items = db.execute("""
        SELECT oi.*, p.product_name, p.image, p.condition, c.category_name,
               u.name as seller_name
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        JOIN users u ON p.seller_id = u.user_id
        WHERE oi.order_id = ?
    """, (order_id,)).fetchall()

    payment = db.execute("SELECT * FROM payments WHERE order_id = ?", (order_id,)).fetchone()
    db.close()
    return render_template('order_detail.html', order=order, items=items, payment=payment)


@app.route('/order/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    """Allow buyers to cancel eligible orders and restore product availability."""
    db = get_db()
    uid = session['user_id']

    try:
        db.execute("BEGIN IMMEDIATE")
        order = db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not order:
            db.rollback()
            db.close()
            flash('Order not found.', 'danger')
            return redirect(url_for('orders'))

        if order['buyer_id'] != uid:
            db.rollback()
            db.close()
            flash('You do not have permission to cancel this order.', 'danger')
            return redirect(url_for('orders'))

        if order['status'] not in ('Confirmed', 'In Progress'):
            db.rollback()
            db.close()
            flash(f"Orders with status '{order['status']}' cannot be cancelled.", 'warning')
            return redirect(url_for('order_detail', order_id=order_id))

        db.execute("UPDATE orders SET status = 'Cancelled' WHERE order_id = ?", (order_id,))
        payment = db.execute("SELECT payment_method FROM payments WHERE order_id = ?", (order_id,)).fetchone()
        if payment:
            new_pay_status = 'Cancelled' if 'Cash' in (payment['payment_method'] or '') else 'Refunded'
            db.execute("UPDATE payments SET status = ? WHERE order_id = ?", (new_pay_status, order_id))

        _restore_products_for_cancelled_order(db, order_id)
        db.commit()
    except Exception:
        db.rollback()
        db.close()
        flash('Could not cancel order due to a database error.', 'danger')
        return redirect(url_for('order_detail', order_id=order_id))

    db.close()
    flash(f'Order #{order_id} has been cancelled and eligible items were re-listed.', 'info')
    return redirect(url_for('order_detail', order_id=order_id))


@app.route('/seller/orders')
@login_required
def seller_orders():
    """Seller Received Orders / Sales Dashboard."""
    db = get_db()
    uid = session['user_id']

    rows = db.execute("""
        SELECT o.order_id, o.order_date, o.status, o.meetup_point, o.delivery_note,
               u.user_id as buyer_id, u.name as buyer_name, u.email as buyer_email, u.phone as buyer_phone,
               pay.payment_method, pay.payment_mode, pay.status as payment_status,
               oi.product_id, oi.quantity, oi.price_at_purchase,
               p.product_name, p.image, p.condition
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        JOIN users u ON o.buyer_id = u.user_id
        LEFT JOIN payments pay ON o.order_id = pay.order_id
        WHERE p.seller_id = ?
        ORDER BY o.order_date DESC, oi.order_item_id ASC
    """, (uid,)).fetchall()

    grouped = {}
    for r in rows:
        oid = r['order_id']
        if oid not in grouped:
            grouped[oid] = {
                'order_id': oid,
                'order_date': r['order_date'],
                'status': r['status'],
                'meetup_point': r['meetup_point'],
                'delivery_note': r['delivery_note'],
                'buyer_id': r['buyer_id'],
                'buyer_name': r['buyer_name'],
                'buyer_email': r['buyer_email'],
                'buyer_phone': r['buyer_phone'],
                'payment_method': r['payment_method'],
                'payment_mode': r['payment_mode'],
                'payment_status': r['payment_status'],
                'items': [],
                'seller_total': 0.0,
            }
        line_total = float(r['price_at_purchase']) * r['quantity']
        grouped[oid]['items'].append({
            'product_id': r['product_id'],
            'product_name': r['product_name'],
            'quantity': r['quantity'],
            'price_at_purchase': r['price_at_purchase'],
            'image': r['image'],
            'condition': r['condition'],
        })
        grouped[oid]['seller_total'] += line_total

    db.close()
    return render_template('seller_orders.html', seller_orders=list(grouped.values()))


@app.route('/seller/order/<int:order_id>/update_status', methods=['POST'])
@login_required
def seller_update_order_status(order_id):
    """Allow a seller to update permitted statuses for orders containing their products."""
    new_status = request.form.get('status', '').strip()
    if new_status not in SELLER_ALLOWED_STATUSES:
        flash('Invalid or unpermitted order status.', 'danger')
        return redirect(url_for('seller_orders'))

    db = get_db()
    uid = session['user_id']

    owns_item = db.execute("""
        SELECT 1
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        WHERE oi.order_id = ? AND p.seller_id = ?
        LIMIT 1
    """, (order_id, uid)).fetchone()

    if not owns_item:
        db.close()
        flash('You are not authorized to update this order.', 'danger')
        return redirect(url_for('seller_orders'))

    order = db.execute("SELECT status FROM orders WHERE order_id = ?", (order_id,)).fetchone()
    if not order:
        db.close()
        flash('Order not found.', 'danger')
        return redirect(url_for('seller_orders'))

    if order['status'] == 'Cancelled':
        db.close()
        flash('Cancelled orders cannot be updated by sellers.', 'warning')
        return redirect(url_for('seller_orders'))

    db.execute("UPDATE orders SET status = ? WHERE order_id = ?", (new_status, order_id))
    db.commit()
    db.close()
    flash(f'Order #{order_id} status updated to {new_status}.', 'success')
    return redirect(url_for('seller_orders'))

# ─────────────────────────────────────────────────────────────
# 6. SELL PRODUCT BRANCH (System Flow Diagram)
# ─────────────────────────────────────────────────────────────
@app.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    """Enter and validate product details, then list product (Sell Product branch)."""
    db = get_db()
    categories = db.execute("SELECT * FROM categories WHERE is_active = 1 ORDER BY category_name ASC").fetchall()

    if request.method == 'POST':
        name        = request.form.get('product_name', '').strip()
        category_id = request.form.get('category_id', '').strip()
        price_str   = request.form.get('price', '').strip()
        condition   = request.form.get('condition', 'Good')
        description = request.form.get('description', '').strip()

        errors = []
        if not name or len(name) < 3:
            errors.append('Product name must be at least 3 characters long.')

        if not category_id or not category_id.isdigit() or not db.execute(
            "SELECT 1 FROM categories WHERE category_id = ? AND is_active = 1", (int(category_id),)
        ).fetchone():
            errors.append('Please select a valid active category.')

        price = 0.0
        try:
            price = float(price_str)
            if price <= 0:
                errors.append('Price must be greater than zero.')
        except ValueError:
            errors.append('Please enter a valid numeric price.')

        if condition not in ['New', 'Like New', 'Good', 'Fair']:
            condition = 'Good'

        # Collect uploaded files from 'images' (multi) or 'image' (single)
        uploaded_files = [
            f for f in (request.files.getlist('images') + request.files.getlist('image'))
            if f and f.filename
        ]
        saved_filenames = []
        if not errors:
            for file in uploaded_files[:5]:  # up to 5 images per product
                saved_name, err_msg = _save_uploaded_image(file, prefix='prod')
                if err_msg:
                    errors.append(err_msg)
                    break
                if saved_name:
                    saved_filenames.append(saved_name)

        if errors:
            for fname in saved_filenames:
                _delete_unused_image(db, fname)
            for err in errors:
                flash(err, 'danger')
            db.close()
            return render_template('add_product.html', categories=categories,
                                   name=name, price=price_str, description=description,
                                   selected_cat=category_id, selected_cond=condition)

        primary_image = saved_filenames[0] if saved_filenames else 'default_product.png'

        cur = db.execute("""
            INSERT INTO products (seller_id, category_id, product_name, description, price, condition, image, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'available')
        """, (session['user_id'], int(category_id), name, description, price, condition, primary_image))
        new_prod_id = cur.lastrowid

        for idx, fname in enumerate(saved_filenames or ['default_product.png']):
            db.execute(
                "INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, ?, ?)",
                (new_prod_id, fname, 1 if idx == 0 else 0)
            )

        db.commit()
        db.close()

        flash(f'Success! "{name}" has been verified and posted for sale.', 'success')
        return redirect(url_for('product_detail', pid=new_prod_id))

    db.close()
    return render_template('add_product.html', categories=categories)


@app.route('/product/edit/<int:pid>', methods=['GET', 'POST'])
@login_required
def edit_product(pid):
    """Edit product listing and manage product gallery images."""
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE product_id = ?", (pid,)).fetchone()

    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('dashboard'))

    if product['seller_id'] != session['user_id'] and session.get('role') != 'Admin':
        db.close()
        flash('You are not authorized to edit this listing.', 'danger')
        return redirect(url_for('product_detail', pid=pid))

    categories = db.execute(
        "SELECT * FROM categories WHERE is_active = 1 OR category_id = ? ORDER BY category_name ASC",
        (product['category_id'],)
    ).fetchall()
    existing_images = db.execute(
        "SELECT * FROM product_images WHERE product_id = ? ORDER BY is_primary DESC, image_id ASC",
        (pid,)
    ).fetchall()

    if request.method == 'POST':
        name        = request.form.get('product_name', '').strip()
        category_id = request.form.get('category_id', '').strip()
        price_str   = request.form.get('price', '').strip()
        condition   = request.form.get('condition', 'Good')
        description = request.form.get('description', '').strip()
        status      = request.form.get('status', 'available')

        if status not in ('available', 'sold'):
            status = product['status']
        if condition not in ('New', 'Like New', 'Good', 'Fair'):
            condition = product['condition']

        if (
            product['status'] == 'sold'
            and status == 'available'
            and _has_active_purchase_order(db, pid)
            and request.form.get('confirm_relist') != '1'
        ):
            status = 'sold'
            flash(
                'Status remained "sold" because this listing was already purchased. Check "Confirm Intentional Relist" to make it available again.',
                'warning'
            )

        if not name or len(name) < 3:
            flash('Product name must be at least 3 characters long.', 'danger')
            is_purchased = _has_active_purchase_order(db, pid)
            db.close()
            return render_template('edit_product.html', product=product, categories=categories, gallery=existing_images, is_purchased=is_purchased)

        try:
            price = float(price_str)
            if price <= 0:
                flash('Price must be greater than zero.', 'danger')
                is_purchased = _has_active_purchase_order(db, pid)
                db.close()
                return render_template('edit_product.html', product=product, categories=categories, gallery=existing_images, is_purchased=is_purchased)
        except ValueError:
            flash('Please enter a valid price.', 'danger')
            is_purchased = _has_active_purchase_order(db, pid)
            db.close()
            return render_template('edit_product.html', product=product, categories=categories, gallery=existing_images, is_purchased=is_purchased)

        # Handle removing selected existing images
        remove_ids = [int(x) for x in request.form.getlist('remove_images') if x.isdigit()]
        removed_filenames = []
        if remove_ids:
            for img_row in existing_images:
                if img_row['image_id'] in remove_ids:
                    removed_filenames.append(img_row['filename'])
                    db.execute("DELETE FROM product_images WHERE image_id = ? AND product_id = ?", (img_row['image_id'], pid))

        # Handle newly uploaded images ('images' or 'image')
        uploaded_files = [
            f for f in (request.files.getlist('images') + request.files.getlist('image'))
            if f and f.filename
        ]
        newly_saved = []
        for file in uploaded_files[:5]:
            saved_name, err_msg = _save_uploaded_image(file, prefix='prod')
            if err_msg:
                for fn in newly_saved:
                    _delete_unused_image(db, fn)
                db.rollback()
                db.close()
                flash(err_msg, 'danger')
                return redirect(url_for('edit_product', pid=pid))
            if saved_name:
                newly_saved.append(saved_name)

        # If legacy single-image replacement was used without explicit remove checkbox and no multi-gallery,
        # keep existing images unless user checked remove; add newly uploaded images to product_images.
        for fname in newly_saved:
            db.execute(
                "INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, ?, 0)",
                (pid, fname)
            )

        # Clean up default placeholder row if real images now exist
        real_imgs = db.execute(
            "SELECT * FROM product_images WHERE product_id = ? AND filename != 'default_product.png' ORDER BY is_primary DESC, image_id ASC",
            (pid,)
        ).fetchall()
        if real_imgs:
            db.execute("DELETE FROM product_images WHERE product_id = ? AND filename = 'default_product.png'", (pid,))
            remaining_imgs = real_imgs
        else:
            remaining_imgs = db.execute(
                "SELECT * FROM product_images WHERE product_id = ? ORDER BY image_id ASC",
                (pid,)
            ).fetchall()
            if not remaining_imgs:
                db.execute(
                    "INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, 'default_product.png', 1)",
                    (pid,)
                )
                remaining_imgs = db.execute(
                    "SELECT * FROM product_images WHERE product_id = ? ORDER BY image_id ASC",
                    (pid,)
                ).fetchall()

        primary_image = remaining_imgs[0]['filename']
        db.execute("UPDATE product_images SET is_primary = CASE WHEN image_id = ? THEN 1 ELSE 0 END WHERE product_id = ?",
                   (remaining_imgs[0]['image_id'], pid))

        db.execute("""
            UPDATE products
            SET product_name = ?, category_id = ?, price = ?, condition = ?,
                description = ?, image = ?, status = ?
            WHERE product_id = ?
        """, (name, int(category_id), price, condition, description, primary_image, status, pid))
        db.commit()

        for fname in removed_filenames:
            _delete_unused_image(db, fname)
        if product['image'] != primary_image:
            _delete_unused_image(db, product['image'])

        db.close()
        flash('Product listing updated successfully!', 'success')
        return redirect(url_for('product_detail', pid=pid))

    is_purchased = _has_active_purchase_order(db, pid)
    db.close()
    return render_template('edit_product.html', product=product, categories=categories, gallery=existing_images, is_purchased=is_purchased)


@app.route('/product/toggle_status/<int:pid>', methods=['POST'])
@login_required
def toggle_product_status(pid):
    """Toggle product status between 'available' and 'sold'."""
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE product_id = ?", (pid,)).fetchone()

    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('dashboard'))

    if product['seller_id'] != session['user_id'] and session.get('role') != 'Admin':
        db.close()
        flash('Permission denied.', 'danger')
        return redirect(url_for('dashboard'))

    if product['status'] == 'sold' and _has_active_purchase_order(db, pid) and request.form.get('confirm_relist') != '1':
        db.close()
        flash(
            'This product has already been purchased in an active order. Use Edit Listing with intentional relist confirmation to make it available again.',
            'warning'
        )
        return redirect(_safe_next_url(request.referrer) or url_for('dashboard'))

    new_status = 'sold' if product['status'] == 'available' else 'available'
    db.execute("UPDATE products SET status = ? WHERE product_id = ?", (new_status, pid))
    db.commit()
    db.close()

    flash(f'Product status updated to "{new_status}".', 'info')
    return redirect(_safe_next_url(request.referrer) or url_for('dashboard'))


@app.route('/product/delete/<int:pid>', methods=['POST'])
@login_required
def delete_product(pid):
    """Delete a listed product and clean up unused uploaded images."""
    db = get_db()
    product = db.execute("SELECT * FROM products WHERE product_id = ?", (pid,)).fetchone()

    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('dashboard'))

    if product['seller_id'] != session['user_id'] and session.get('role') != 'Admin':
        db.close()
        flash('Permission denied.', 'danger')
        return redirect(url_for('dashboard'))

    _delete_product_and_images(db, pid, main_image=product['image'])

    db.close()
    flash('Product listing has been deleted.', 'info')
    return redirect(url_for('dashboard'))


# ─────────────────────────────────────────────────────────────
# 7. WISHLIST
# ─────────────────────────────────────────────────────────────
@app.route('/wishlist')
@login_required
def wishlist():
    """View user's wishlist."""
    db = get_db()
    uid = session['user_id']
    items = db.execute("""
        SELECT w.wishlist_id, w.added_date,
               p.product_id, p.product_name, p.price, p.condition, p.image, p.status,
               c.category_name, u.name as seller_name
        FROM wishlist w
        JOIN products p ON w.product_id = p.product_id
        JOIN categories c ON p.category_id = c.category_id
        JOIN users u ON p.seller_id = u.user_id
        WHERE w.user_id = ?
        ORDER BY w.added_date DESC
    """, (uid,)).fetchall()
    db.close()
    return render_template('wishlist.html', items=items)


@app.route('/wishlist/add/<int:pid>', methods=['POST'])
@login_required
def add_to_wishlist(pid):
    """Add product to wishlist."""
    db = get_db()
    uid = session['user_id']

    prod = db.execute("SELECT product_id FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not prod:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('products'))

    exists = db.execute(
        "SELECT wishlist_id FROM wishlist WHERE user_id = ? AND product_id = ?",
        (uid, pid)
    ).fetchone()

    if not exists:
        db.execute("INSERT INTO wishlist (user_id, product_id) VALUES (?, ?)", (uid, pid))
        db.commit()
        flash('Product added to your wishlist!', 'success')
    else:
        flash('Item is already in your wishlist.', 'info')

    db.close()
    return redirect(_safe_next_url(request.referrer) or url_for('products'))


@app.route('/wishlist/remove/<int:wid>', methods=['POST'])
@login_required
def remove_from_wishlist(wid):
    """Remove item from wishlist."""
    db = get_db()
    uid = session['user_id']
    db.execute("DELETE FROM wishlist WHERE wishlist_id = ? AND user_id = ?", (wid, uid))
    db.commit()
    db.close()
    flash('Item removed from wishlist.', 'info')
    return redirect(url_for('wishlist'))


@app.route('/wishlist/move_to_cart/<int:wid>', methods=['POST'])
@login_required
def move_to_cart(wid):
    """Move an available, non-owned product from Wishlist to Cart."""
    db = get_db()
    uid = session['user_id']

    item = db.execute("""
        SELECT w.wishlist_id, p.product_id, p.product_name, p.seller_id, p.status
        FROM wishlist w
        JOIN products p ON w.product_id = p.product_id
        WHERE w.wishlist_id = ? AND w.user_id = ?
    """, (wid, uid)).fetchone()

    if not item:
        db.close()
        flash('Wishlist item not found.', 'warning')
        return redirect(url_for('wishlist'))

    if item['seller_id'] == uid:
        db.close()
        flash('You cannot add your own listed product to your cart.', 'warning')
        return redirect(url_for('wishlist'))

    if item['status'] != 'available':
        db.close()
        flash(f'"{item["product_name"]}" is already sold or unavailable.', 'warning')
        return redirect(url_for('wishlist'))

    user_cart = get_or_create_cart(db, uid)
    existing = db.execute(
        "SELECT * FROM cart_items WHERE cart_id = ? AND product_id = ?",
        (user_cart['cart_id'], item['product_id'])
    ).fetchone()
    if existing:
        db.execute("UPDATE cart_items SET quantity = quantity + 1 WHERE cart_item_id = ?", (existing['cart_item_id'],))
    else:
        db.execute("INSERT INTO cart_items (cart_id, product_id, quantity) VALUES (?, ?, 1)", (user_cart['cart_id'], item['product_id']))

    db.execute("DELETE FROM wishlist WHERE wishlist_id = ?", (wid,))
    db.commit()
    db.close()
    flash('Item moved to cart!', 'success')
    return redirect(url_for('cart'))


# ─────────────────────────────────────────────────────────────
# 8. DIRECT REVIEWS (Verified Buyers Only, One Review Per Buyer/Product)
# ─────────────────────────────────────────────────────────────
@app.route('/review/add/<int:pid>', methods=['POST'])
@login_required
def add_review(pid):
    """Submit verified-buyer review directly connected to User and Product."""
    rating_val = request.form.get('rating', '5')
    comment    = request.form.get('comment', '').strip()

    try:
        rating = int(rating_val)
        if rating < 1 or rating > 5:
            rating = 5
    except ValueError:
        rating = 5

    if not comment:
        flash('Please write a brief comment with your review.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    db = get_db()
    uid = session['user_id']

    prod = db.execute("SELECT seller_id FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not prod:
        db.close()
        flash('Product does not exist.', 'danger')
        return redirect(url_for('products'))

    if prod['seller_id'] == uid:
        db.close()
        flash('You cannot review your own listing.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    has_eligible_order = db.execute("""
        SELECT 1
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.buyer_id = ? AND oi.product_id = ? AND o.status IN ('Confirmed', 'In Progress', 'Delivered')
        LIMIT 1
    """, (uid, pid)).fetchone()

    if not has_eligible_order:
        db.close()
        flash('Only verified buyers who purchased this product can leave a review.', 'warning')
        return redirect(url_for('product_detail', pid=pid))

    already_reviewed = db.execute(
        "SELECT review_id FROM reviews WHERE user_id = ? AND product_id = ?",
        (uid, pid)
    ).fetchone()
    if already_reviewed:
        db.close()
        flash('You have already reviewed this product.', 'info')
        return redirect(url_for('product_detail', pid=pid))

    db.execute("""
        INSERT INTO reviews (user_id, product_id, rating, comment)
        VALUES (?, ?, ?, ?)
    """, (uid, pid, rating, comment))
    db.commit()
    db.close()

    flash('Thank you! Your verified review has been submitted.', 'success')
    return redirect(url_for('product_detail', pid=pid))


# ─────────────────────────────────────────────────────────────
# 9. DIRECT MESSAGES (sender_id & receiver_id + product context)
# ─────────────────────────────────────────────────────────────
@app.route('/messages', methods=['GET', 'POST'])
@login_required
def messages():
    """Direct student messaging with optional product context."""
    db = get_db()
    uid = session['user_id']

    if request.method == 'POST':
        receiver_id = request.form.get('receiver_id', '').strip()
        msg_text    = request.form.get('message', '').strip()
        raw_pid     = request.form.get('product_id', '').strip()

        if not receiver_id.isdigit() or int(receiver_id) == uid or not msg_text:
            db.close()
            flash('Please select a valid recipient and enter a message.', 'warning')
            return redirect(url_for('messages'))

        recipient = db.execute("SELECT user_id FROM users WHERE user_id = ? AND is_active = 1", (int(receiver_id),)).fetchone()
        if not recipient:
            db.close()
            flash('Recipient account not found.', 'danger')
            return redirect(url_for('messages'))

        product_id = None
        if raw_pid.isdigit():
            p_row = db.execute("SELECT product_id FROM products WHERE product_id = ?", (int(raw_pid),)).fetchone()
            if p_row:
                product_id = p_row['product_id']

        db.execute("""
            INSERT INTO messages (sender_id, receiver_id, product_id, message)
            VALUES (?, ?, ?, ?)
        """, (uid, int(receiver_id), product_id, msg_text))
        db.commit()
        db.close()
        flash('Message sent successfully!', 'success')
        return redirect(url_for('messages', chat_with=receiver_id))

    chat_with = request.args.get('chat_with')
    raw_product_id = request.args.get('product_id', '').strip()
    context_product = None
    if raw_product_id.isdigit():
        context_product = db.execute(
            "SELECT product_id, product_name, price, image, status FROM products WHERE product_id = ?",
            (int(raw_product_id),)
        ).fetchone()

    active_chat_user = None
    chat_history = []

    if chat_with and chat_with.isdigit() and int(chat_with) != uid:
        active_chat_user = db.execute(
            "SELECT user_id, name, email, profile FROM users WHERE user_id = ?",
            (int(chat_with),)
        ).fetchone()

        if active_chat_user:
            db.execute("""
                UPDATE messages SET status = 'read'
                WHERE sender_id = ? AND receiver_id = ? AND status = 'unread'
            """, (int(chat_with), uid))
            db.commit()

            chat_history = db.execute("""
                SELECT m.*, u.name as sender_name,
                       p.product_name as context_product_name, p.price as context_product_price
                FROM messages m
                JOIN users u ON m.sender_id = u.user_id
                LEFT JOIN products p ON m.product_id = p.product_id
                WHERE (m.sender_id = ? AND m.receiver_id = ?)
                   OR (m.sender_id = ? AND m.receiver_id = ?)
                ORDER BY m.sent_date ASC
            """, (uid, int(chat_with), int(chat_with), uid)).fetchall()

    conversations = db.execute("""
        SELECT u.user_id, u.name, u.profile,
               (SELECT message FROM messages 
                WHERE (sender_id = u.user_id AND receiver_id = ?) OR (sender_id = ? AND receiver_id = u.user_id)
                ORDER BY sent_date DESC LIMIT 1) as last_message,
               (SELECT sent_date FROM messages 
                WHERE (sender_id = u.user_id AND receiver_id = ?) OR (sender_id = ? AND receiver_id = u.user_id)
                ORDER BY sent_date DESC LIMIT 1) as last_date,
               (SELECT COUNT(*) FROM messages 
                WHERE sender_id = u.user_id AND receiver_id = ? AND status = 'unread') as unread_count
        FROM users u
        WHERE u.user_id != ?
          AND EXISTS (
              SELECT 1 FROM messages m
              WHERE (m.sender_id = u.user_id AND m.receiver_id = ?)
                 OR (m.sender_id = ? AND m.receiver_id = u.user_id)
          )
        ORDER BY last_date DESC
    """, (uid, uid, uid, uid, uid, uid, uid, uid)).fetchall()

    all_users = db.execute(
        "SELECT user_id, name, role FROM users WHERE user_id != ? AND is_active = 1 ORDER BY name ASC",
        (uid,)
    ).fetchall()

    db.close()
    return render_template(
        'messages.html',
        conversations=conversations,
        active_chat_user=active_chat_user,
        chat_history=chat_history,
        all_users=all_users,
        selected_receiver=chat_with,
        context_product=context_product
    )


@app.route('/messages/poll')
@login_required
def messages_poll():
    """Lightweight JSON polling endpoint for auto-refreshing active chat and unread counts."""
    db = get_db()
    uid = session['user_id']
    chat_with_raw = request.args.get('chat_with', '').strip()
    after_id_raw = request.args.get('after_id', '0').strip()

    try:
        after_id = max(0, int(after_id_raw))
    except (TypeError, ValueError):
        after_id = 0

    new_messages = []
    if chat_with_raw.isdigit() and int(chat_with_raw) != uid:
        partner_id = int(chat_with_raw)
        partner = db.execute("SELECT user_id FROM users WHERE user_id = ?", (partner_id,)).fetchone()
        if partner:
            # Mark incoming messages in the active conversation as read
            db.execute("""
                UPDATE messages SET status = 'read'
                WHERE sender_id = ? AND receiver_id = ? AND status = 'unread'
            """, (partner_id, uid))
            db.commit()

            rows = db.execute("""
                SELECT m.message_id, m.sender_id, m.receiver_id, m.product_id, m.message,
                       m.status, m.sent_date, u.name as sender_name,
                       p.product_name as context_product_name, p.price as context_product_price
                FROM messages m
                JOIN users u ON m.sender_id = u.user_id
                LEFT JOIN products p ON m.product_id = p.product_id
                WHERE m.message_id > ?
                  AND ((m.sender_id = ? AND m.receiver_id = ?)
                    OR (m.sender_id = ? AND m.receiver_id = ?))
                ORDER BY m.message_id ASC
            """, (after_id, uid, partner_id, partner_id, uid)).fetchall()
            new_messages = [dict(r) for r in rows]

    unread_total = db.execute(
        "SELECT COUNT(*) as cnt FROM messages WHERE receiver_id = ? AND status = 'unread'",
        (uid,)
    ).fetchone()['cnt']

    unread_rows = db.execute("""
        SELECT sender_id, COUNT(*) as cnt
        FROM messages
        WHERE receiver_id = ? AND status = 'unread'
        GROUP BY sender_id
    """, (uid,)).fetchall()
    unread_by_user = {str(r['sender_id']): r['cnt'] for r in unread_rows}

    db.close()
    return jsonify({
        'ok': True,
        'current_user_id': uid,
        'messages': new_messages,
        'unread_total': unread_total,
        'unread_by_user': unread_by_user,
    })


# ─────────────────────────────────────────────────────────────
# 10. USER DASHBOARD & PROFILE MANAGEMENT
# ─────────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    """Student Dashboard with overview of listings, sales orders, and purchases."""
    db = get_db()
    uid = session['user_id']

    my_products = db.execute("""
        SELECT p.*, c.category_name,
               (SELECT COUNT(*) FROM reviews r WHERE r.product_id = p.product_id) as review_count
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        WHERE p.seller_id = ?
        ORDER BY p.created_at DESC
    """, (uid,)).fetchall()

    my_orders = db.execute("""
        SELECT o.*, p.payment_method,
               (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.order_id) as item_count
        FROM orders o
        LEFT JOIN payments p ON o.order_id = p.order_id
        WHERE o.buyer_id = ?
        ORDER BY o.order_date DESC
        LIMIT 5
    """, (uid,)).fetchall()

    seller_orders_count = db.execute("""
        SELECT COUNT(DISTINCT o.order_id) as c
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        JOIN products p ON oi.product_id = p.product_id
        WHERE p.seller_id = ?
    """, (uid,)).fetchone()['c']

    stats = {
        'total_listed': len(my_products),
        'active_listings': sum(1 for p in my_products if p['status'] == 'available'),
        'items_sold': sum(1 for p in my_products if p['status'] == 'sold'),
        'total_orders': db.execute("SELECT COUNT(*) as c FROM orders WHERE buyer_id = ?", (uid,)).fetchone()['c'],
        'seller_orders_count': seller_orders_count,
    }

    db.close()
    return render_template('dashboard.html',
                           my_products=my_products,
                           my_orders=my_orders,
                           stats=stats)


def _validate_academic_info(department, semester, academic_year, hostel_block):
    """Validate optional student academic profile fields against length and safe character rules."""
    fields = [
        ('Department', department, 100),
        ('Semester', semester, 30),
        ('Academic Year', academic_year, 30),
        ('Hostel / Campus Block', hostel_block, 100),
    ]
    for label, val, max_len in fields:
        if len(val) > max_len:
            return False, f'{label} must be {max_len} characters or fewer.'
        if any(ch in val for ch in ('<', '>')) or any(ord(ch) < 32 for ch in val):
            return False, f'{label} contains invalid characters.'

    if semester:
        if re.fullmatch(r'-?\d+', semester):
            sem_num = int(semester)
            if sem_num < 1 or sem_num > 12:
                return False, 'Semester number must be between 1 and 12.'
        elif not re.fullmatch(r'[A-Za-z0-9\s\-/()&.]+', semester):
            return False, 'Semester contains unsupported characters.'

    if academic_year and not re.fullmatch(r'[A-Za-z0-9\s\-/()]+', academic_year):
        return False, 'Academic Year contains unsupported characters.'

    return True, None


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Profile management including academic information."""
    db = get_db()
    uid = session['user_id']
    user = db.execute("SELECT * FROM users WHERE user_id = ?", (uid,)).fetchone()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'update_profile':
            name  = request.form.get('name', '').strip()
            phone = request.form.get('phone', '').strip()

            if not name:
                flash('Name cannot be empty.', 'danger')
                db.close()
                return redirect(url_for('profile'))

            if len(phone) > 20:
                flash('Phone number must be 20 characters or fewer.', 'danger')
                db.close()
                return redirect(url_for('profile'))

            is_student_profile = (user['role'] != 'Admin')
            if is_student_profile:
                department    = request.form.get('department', '').strip()
                semester      = request.form.get('semester', '').strip()
                academic_year = request.form.get('academic_year', '').strip()
                hostel_block  = request.form.get('hostel_block', '').strip()

                valid_acad, acad_err = _validate_academic_info(department, semester, academic_year, hostel_block)
                if not valid_acad:
                    flash(acad_err, 'danger')
                    db.close()
                    return redirect(url_for('profile'))

            old_profile = user['profile']
            profile_image = old_profile
            if 'profile_image' in request.files:
                file = request.files['profile_image']
                if file and file.filename != '':
                    saved_name, err_msg = _save_uploaded_image(file, prefix='avatar')
                    if err_msg:
                        flash(err_msg, 'danger')
                        db.close()
                        return redirect(url_for('profile'))
                    if saved_name:
                        profile_image = saved_name

            if is_student_profile:
                db.execute("""
                    UPDATE users
                    SET name = ?, phone = ?, profile = ?,
                        department = ?, semester = ?, academic_year = ?, hostel_block = ?
                    WHERE user_id = ?
                """, (name, phone, profile_image,
                      department or None, semester or None, academic_year or None, hostel_block or None,
                      uid))
            else:
                db.execute("""
                    UPDATE users SET name = ?, phone = ?, profile = ? WHERE user_id = ?
                """, (name, phone, profile_image, uid))
            db.commit()

            if profile_image != old_profile:
                _delete_unused_image(db, old_profile)

            session['name']    = name
            session['profile'] = profile_image
            flash('Profile updated successfully!', 'success')

        elif action == 'send_password_otp':
            current_pwd = request.form.get('current_password', '')
            if not check_password_hash(user['password'], current_pwd):
                flash('Current password is incorrect.', 'danger')
                db.close()
                return redirect(url_for('profile'))

            otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
            now = datetime.now()
            expires_at = now + timedelta(minutes=5)
            resend_at = now + timedelta(seconds=30)

            db.execute("DELETE FROM email_otp WHERE email = ?", (user['email'],))
            db.execute("""
                INSERT INTO email_otp
                    (email, otp_hash, name, password_hash, phone, role, purpose, attempts, created_at, expires_at, resend_available_at)
                VALUES (?, ?, ?, ?, ?, ?, 'password_change', 0, ?, ?, ?)
            """, (
                user['email'],
                generate_password_hash(otp),
                user['name'],
                generate_password_hash(secrets.token_hex(16)),
                user['phone'],
                user['role'],
                now.strftime('%Y-%m-%d %H:%M:%S'),
                expires_at.strftime('%Y-%m-%d %H:%M:%S'),
                resend_at.strftime('%Y-%m-%d %H:%M:%S'),
            ))
            db.commit()
            db.close()

            sent_ok, send_msg = send_otp_email(user['email'], otp, user['name'], 'password_change')
            if not sent_ok:
                db = get_db()
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
                db.commit()
                db.close()
                flash(f'Failed to send OTP email: {send_msg}', 'danger')
                return redirect(url_for('profile'))

            session['pwd_otp_stage'] = 'verify'
            session['pwd_otp_user_id'] = uid
            session['pwd_otp_email'] = user['email']
            session.pop('pwd_otp_verified_user_id', None)
            session.pop('pwd_otp_verified_at', None)
            flash(f"A 6-digit verification OTP has been sent to {user['email']}.", 'success')
            return redirect(url_for('profile'))

        elif action == 'resend_password_otp':
            pending = db.execute(
                "SELECT * FROM email_otp WHERE email = ? AND purpose = 'password_change'",
                (user['email'],)
            ).fetchone()
            if (
                not pending
                or session.get('pwd_otp_stage') != 'verify'
                or session.get('pwd_otp_user_id') != uid
                or session.get('pwd_otp_email') != user['email']
            ):
                db.close()
                session.pop('pwd_otp_stage', None)
                session.pop('pwd_otp_user_id', None)
                session.pop('pwd_otp_email', None)
                flash('Password change OTP session expired. Please enter your current password and send OTP again.', 'warning')
                return redirect(url_for('profile'))

            now = datetime.now()
            resend_dt = datetime.strptime(pending['resend_available_at'][:19], '%Y-%m-%d %H:%M:%S')
            if now < resend_dt:
                wait_sec = max(1, int((resend_dt - now).total_seconds()))
                db.close()
                flash(f'Please wait {wait_sec} seconds before requesting a new OTP.', 'warning')
                return redirect(url_for('profile'))

            new_otp = f"{secrets.SystemRandom().randint(100000, 999999)}"
            db.close()
            sent_ok, send_msg = send_otp_email(user['email'], new_otp, user['name'], 'password_change')
            if not sent_ok:
                flash(f'Failed to send OTP email: {send_msg}', 'danger')
                return redirect(url_for('profile'))

            new_exp = now + timedelta(minutes=5)
            new_res = now + timedelta(seconds=30)
            db = get_db()
            db.execute("""
                UPDATE email_otp
                SET otp_hash = ?, attempts = 0, expires_at = ?, resend_available_at = ?
                WHERE email = ? AND purpose = 'password_change'
            """, (
                generate_password_hash(new_otp),
                new_exp.strftime('%Y-%m-%d %H:%M:%S'),
                new_res.strftime('%Y-%m-%d %H:%M:%S'),
                user['email'],
            ))
            db.commit()
            db.close()
            flash(f"A fresh 6-digit verification OTP has been sent to {user['email']}.", 'success')
            return redirect(url_for('profile'))

        elif action == 'verify_password_otp':
            entered_otp = request.form.get('otp', '').strip()
            pending = db.execute(
                "SELECT * FROM email_otp WHERE email = ? AND purpose = 'password_change'",
                (user['email'],)
            ).fetchone()
            if (
                not pending
                or session.get('pwd_otp_stage') != 'verify'
                or session.get('pwd_otp_user_id') != uid
                or session.get('pwd_otp_email') != user['email']
            ):
                db.close()
                session.pop('pwd_otp_stage', None)
                session.pop('pwd_otp_user_id', None)
                session.pop('pwd_otp_email', None)
                flash('Password change OTP session expired. Please request a new OTP.', 'warning')
                return redirect(url_for('profile'))

            if not entered_otp or len(entered_otp) != 6 or not entered_otp.isdigit():
                db.close()
                flash('Please enter a valid 6-digit verification OTP.', 'danger')
                return redirect(url_for('profile'))

            now = datetime.now()
            exp_dt = datetime.strptime(pending['expires_at'][:19], '%Y-%m-%d %H:%M:%S')
            if pending['attempts'] >= 5:
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
                db.commit()
                db.close()
                session.pop('pwd_otp_stage', None)
                session.pop('pwd_otp_user_id', None)
                session.pop('pwd_otp_email', None)
                flash('Maximum verification attempts (5) exceeded. Please send a new OTP.', 'danger')
                return redirect(url_for('profile'))

            if now > exp_dt:
                db.close()
                flash('Your OTP has expired (5-minute limit). Please click "Resend OTP" to receive a new code.', 'danger')
                return redirect(url_for('profile'))

            if check_password_hash(pending['otp_hash'], entered_otp):
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
                db.commit()
                db.close()
                session['pwd_otp_stage'] = 'verified'
                session['pwd_otp_verified_user_id'] = uid
                session['pwd_otp_verified_at'] = now.strftime('%Y-%m-%d %H:%M:%S')
                flash('OTP verified! Please enter your current password and new password below.', 'success')
                return redirect(url_for('profile'))

            new_attempts = pending['attempts'] + 1
            remaining = 5 - new_attempts
            if remaining <= 0:
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
                db.commit()
                db.close()
                session.pop('pwd_otp_stage', None)
                session.pop('pwd_otp_user_id', None)
                session.pop('pwd_otp_email', None)
                flash('Incorrect OTP. Maximum verification attempts (5) exceeded. Please send a new OTP.', 'danger')
                return redirect(url_for('profile'))

            db.execute(
                "UPDATE email_otp SET attempts = ? WHERE email = ? AND purpose = 'password_change'",
                (new_attempts, user['email'])
            )
            db.commit()
            db.close()
            flash(f'Incorrect verification code. You have {remaining} attempt(s) remaining.', 'danger')
            return redirect(url_for('profile'))

        elif action == 'cancel_password_otp':
            db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
            db.commit()
            for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email', 'pwd_otp_verified_user_id', 'pwd_otp_verified_at'):
                session.pop(k, None)
            flash('Password change verification reset.', 'info')

        elif action == 'change_password':
            verified_at_str = session.get('pwd_otp_verified_at', '')
            is_otp_verified = False
            if (
                session.get('pwd_otp_stage') == 'verified'
                and session.get('pwd_otp_verified_user_id') == uid
                and verified_at_str
            ):
                try:
                    ver_dt = datetime.strptime(verified_at_str[:19], '%Y-%m-%d %H:%M:%S')
                    is_otp_verified = (datetime.now() - ver_dt) <= timedelta(minutes=10)
                except ValueError:
                    is_otp_verified = False

            if not is_otp_verified:
                for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email', 'pwd_otp_verified_user_id', 'pwd_otp_verified_at'):
                    session.pop(k, None)
                flash('Please verify your email OTP before changing your password.', 'danger')
                db.close()
                return redirect(url_for('profile'))

            current_pwd = request.form.get('current_password', '')
            new_pwd     = request.form.get('new_password', '')
            confirm_pwd = request.form.get('confirm_password', '')

            if not check_password_hash(user['password'], current_pwd):
                flash('Current password is incorrect.', 'danger')
            elif new_pwd != confirm_pwd:
                flash('New passwords do not match.', 'danger')
            elif len(new_pwd) < 6:
                flash('New password must be at least 6 characters.', 'danger')
            else:
                new_hash = generate_password_hash(new_pwd)
                db.execute("UPDATE users SET password = ? WHERE user_id = ?", (new_hash, uid))
                db.execute("DELETE FROM email_otp WHERE email = ? AND purpose = 'password_change'", (user['email'],))
                db.commit()
                for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email', 'pwd_otp_verified_user_id', 'pwd_otp_verified_at'):
                    session.pop(k, None)
                flash('Password changed successfully.', 'success')

        db.close()
        return redirect(url_for('profile'))

    pwd_stage = 'idle'
    pwd_expires_in_sec = 0
    pwd_cooldown_sec = 0
    pwd_attempts_left = 5
    now = datetime.now()

    sess_stage = session.get('pwd_otp_stage')
    if sess_stage == 'verify' and session.get('pwd_otp_user_id') == uid and session.get('pwd_otp_email') == user['email']:
        pending_pwd = db.execute(
            "SELECT * FROM email_otp WHERE email = ? AND purpose = 'password_change'",
            (user['email'],)
        ).fetchone()
        if pending_pwd:
            exp_dt = datetime.strptime(pending_pwd['expires_at'][:19], '%Y-%m-%d %H:%M:%S')
            res_dt = datetime.strptime(pending_pwd['resend_available_at'][:19], '%Y-%m-%d %H:%M:%S')
            pwd_stage = 'verify'
            pwd_expires_in_sec = max(0, int((exp_dt - now).total_seconds()))
            pwd_cooldown_sec = max(0, int((res_dt - now).total_seconds()))
            pwd_attempts_left = max(0, 5 - pending_pwd['attempts'])
        else:
            for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email'):
                session.pop(k, None)
    elif sess_stage == 'verified' and session.get('pwd_otp_verified_user_id') == uid:
        verified_at_str = session.get('pwd_otp_verified_at', '')
        try:
            ver_dt = datetime.strptime(verified_at_str[:19], '%Y-%m-%d %H:%M:%S')
            if (now - ver_dt) <= timedelta(minutes=10):
                pwd_stage = 'verified'
            else:
                for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email', 'pwd_otp_verified_user_id', 'pwd_otp_verified_at'):
                    session.pop(k, None)
        except ValueError:
            for k in ('pwd_otp_stage', 'pwd_otp_user_id', 'pwd_otp_email', 'pwd_otp_verified_user_id', 'pwd_otp_verified_at'):
                session.pop(k, None)

    db.close()
    return render_template(
        'profile.html',
        user=user,
        pwd_stage=pwd_stage,
        pwd_expires_in_sec=pwd_expires_in_sec,
        pwd_cooldown_sec=pwd_cooldown_sec,
        pwd_attempts_left=pwd_attempts_left,
    )


# ─────────────────────────────────────────────────────────────
# 11. ADMIN MANAGEMENT (User.role == 'Admin')
# ─────────────────────────────────────────────────────────────
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    """Admin Dashboard with marketplace metrics, chart analytics, and CSV reporting."""
    db = get_db()
    stats = {
        'total_users':          db.execute("SELECT COUNT(*) as c FROM users").fetchone()['c'],
        'total_students':       db.execute("SELECT COUNT(*) as c FROM users WHERE role='Student'").fetchone()['c'],
        'active_students':      db.execute("SELECT COUNT(*) as c FROM users WHERE role='Student' AND is_active=1").fetchone()['c'],
        'total_products':       db.execute("SELECT COUNT(*) as c FROM products").fetchone()['c'],
        'available_products':   db.execute("SELECT COUNT(*) as c FROM products WHERE status='available'").fetchone()['c'],
        'total_orders':         db.execute("SELECT COUNT(*) as c FROM orders").fetchone()['c'],
        'active_orders':        db.execute("SELECT COUNT(*) as c FROM orders WHERE status IN ('Confirmed', 'In Progress', 'Delivered')").fetchone()['c'],
        'cancelled_orders':     db.execute("SELECT COUNT(*) as c FROM orders WHERE status='Cancelled'").fetchone()['c'],
        'successful_payments':  db.execute("SELECT COUNT(*) as c FROM payments WHERE status='Completed'").fetchone()['c'],
        'failed_payments':      db.execute("SELECT COUNT(*) as c FROM payments WHERE status='Failed'").fetchone()['c'],
        'pending_reports':      db.execute("SELECT COUNT(*) as c FROM product_reports WHERE status='Pending'").fetchone()['c'],
        'total_revenue':        db.execute("""
            SELECT COALESCE(SUM(o.total_amount), 0) as c
            FROM orders o
            LEFT JOIN payments p ON o.order_id = p.order_id
            WHERE o.status != 'Cancelled'
              AND COALESCE(p.status, 'Completed') != 'Failed'
        """).fetchone()['c'],
    }

    cat_rows = db.execute("""
        SELECT c.category_name, COUNT(p.product_id) as cnt
        FROM categories c
        LEFT JOIN products p ON c.category_id = p.category_id
        GROUP BY c.category_id
        ORDER BY cnt DESC, c.category_name ASC
    """).fetchall()

    chart_data = {
        'categories': {
            'labels': [r['category_name'] for r in cat_rows],
            'counts': [r['cnt'] for r in cat_rows],
        },
        'orders': {
            'labels': ['Active Orders', 'Cancelled Orders'],
            'counts': [stats['active_orders'], stats['cancelled_orders']],
        },
        'payments': {
            'labels': ['Completed Payments', 'Failed Payments'],
            'counts': [stats['successful_payments'], stats['failed_payments']],
        },
    }

    recent_orders = db.execute("""
        SELECT o.*, u.name as buyer_name, p.payment_method, p.status as payment_status
        FROM orders o
        JOIN users u ON o.buyer_id = u.user_id
        LEFT JOIN payments p ON o.order_id = p.order_id
        ORDER BY o.order_date DESC, o.order_id DESC
        LIMIT 8
    """).fetchall()

    recent_products = db.execute("""
        SELECT p.*, u.name as seller_name, c.category_name
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        ORDER BY p.created_at DESC, p.product_id DESC
        LIMIT 6
    """).fetchall()

    db.close()
    return render_template('admin/dashboard.html',
                           stats=stats,
                           chart_data=chart_data,
                           recent_orders=recent_orders,
                           recent_products=recent_products)


@app.route('/admin/export/orders-csv')
@login_required
@admin_required
def admin_export_orders_csv():
    """Admin: Download sanitized UTF-8 CSV report of orders and payment transactions."""
    db = get_db()
    rows = db.execute("""
        SELECT o.order_id, o.order_date, o.status as order_status, o.total_amount,
               o.meetup_point, o.delivery_note,
               u.name as buyer_name, u.email as buyer_email, u.phone as buyer_phone,
               p.transaction_id, p.payment_method, p.payment_mode, p.status as payment_status, p.payment_date,
               (SELECT GROUP_CONCAT(pr.product_name || ' (x' || oi.quantity || ')', '; ')
                FROM order_items oi
                JOIN products pr ON oi.product_id = pr.product_id
                WHERE oi.order_id = o.order_id) as products_summary
        FROM orders o
        JOIN users u ON o.buyer_id = u.user_id
        LEFT JOIN payments p ON o.order_id = p.order_id
        ORDER BY o.order_date DESC, o.order_id DESC
    """).fetchall()
    db.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Order ID', 'Order Date', 'Order Status', 'Buyer Name', 'Buyer Email',
        'Buyer Phone', 'Products', 'Total Amount (INR)', 'Meetup Point',
        'Delivery Note', 'Transaction ID', 'Payment Method', 'Payment Mode',
        'Payment Status', 'Payment Date'
    ])
    for r in rows:
        writer.writerow([
            _csv_safe(r['order_id']),
            _csv_safe(r['order_date']),
            _csv_safe(r['order_status']),
            _csv_safe(r['buyer_name']),
            _csv_safe(r['buyer_email']),
            _csv_safe(r['buyer_phone'] or ''),
            _csv_safe(r['products_summary'] or ''),
            f"{float(r['total_amount'] or 0):.2f}",
            _csv_safe(r['meetup_point'] or ''),
            _csv_safe(r['delivery_note'] or ''),
            _csv_safe(r['transaction_id'] or ''),
            _csv_safe(r['payment_method'] or ''),
            _csv_safe(r['payment_mode'] or ''),
            _csv_safe(r['payment_status'] or ''),
            _csv_safe(r['payment_date'] or ''),
        ])

    return Response(
        output.getvalue(),
        mimetype='text/csv; charset=utf-8',
        headers={'Content-Disposition': 'attachment; filename="collegemarket_orders_report.csv"'}
    )


@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """Admin: Manage Users (paginated)."""
    db = get_db()
    search = request.args.get('search', '').strip()
    per_page = 10

    where_sql = "FROM users u"
    params = []
    if search:
        where_sql += " WHERE u.name LIKE ? OR u.email LIKE ?"
        params.extend([f'%{search}%', f'%{search}%'])

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    users = db.execute(
        f"""
        SELECT u.*,
               (SELECT COUNT(*) FROM products WHERE seller_id = u.user_id) as listed_count,
               (SELECT COUNT(*) FROM orders WHERE buyer_id = u.user_id) as orders_count
        {where_sql}
        ORDER BY u.created_at DESC, u.user_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()

    db.close()
    return render_template('admin/users.html', users=users, search=search,
                           page=page, total_pages=total_pages, total_count=total_count)


@app.route('/admin/toggle_user/<int:uid>', methods=['POST'])
@login_required
@admin_required
def toggle_user(uid):
    """Admin: Toggle active status of a user (POST only)."""
    if uid == session['user_id']:
        flash('You cannot deactivate your own admin account.', 'warning')
        return redirect(url_for('admin_users'))

    db = get_db()
    user = db.execute("SELECT is_active FROM users WHERE user_id = ?", (uid,)).fetchone()
    if user:
        new_status = 0 if user['is_active'] else 1
        db.execute("UPDATE users SET is_active = ? WHERE user_id = ?", (new_status, uid))
        db.commit()
        flash('User status updated successfully.', 'success')
    db.close()
    return redirect(url_for('admin_users'))


@app.route('/admin/change_role/<int:uid>', methods=['POST'])
@login_required
@admin_required
def change_role(uid):
    """Admin: Change user role between Student and Admin."""
    if uid == session['user_id']:
        flash('You cannot alter your own admin role.', 'warning')
        return redirect(url_for('admin_users'))

    new_role = request.form.get('role')
    if new_role in ['Student', 'Admin']:
        db = get_db()
        db.execute("UPDATE users SET role = ? WHERE user_id = ?", (new_role, uid))
        db.commit()
        db.close()
        flash('User role updated successfully.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/products')
@login_required
@admin_required
def admin_products():
    """Admin: Manage official CollegeMarket products & moderate student listings (paginated)."""
    db = get_db()
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    listing_type = request.args.get('listing_type', '').strip()
    featured = request.args.get('featured', '').strip()
    per_page = 10

    where_sql = """
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        JOIN categories c ON p.category_id = c.category_id
        WHERE 1=1
    """
    params = []

    if search:
        where_sql += " AND (p.product_name LIKE ? OR u.name LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    if status in ['available', 'sold']:
        where_sql += " AND p.status = ?"
        params.append(status)

    if listing_type == 'official':
        where_sql += " AND (p.is_official = 1 OR u.role = 'Admin')"
    elif listing_type == 'student':
        where_sql += " AND p.is_official = 0 AND u.role = 'Student'"

    if featured == '1':
        where_sql += " AND p.is_featured = 1"

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    all_products = db.execute(
        f"""
        SELECT p.*, u.name as seller_name, u.role as seller_role, c.category_name
        {where_sql}
        ORDER BY p.is_featured DESC, p.created_at DESC, p.product_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()
    return render_template('admin/products.html',
                           products=all_products,
                           search=search,
                           selected_status=status,
                           selected_listing_type=listing_type,
                           selected_featured=featured,
                           page=page,
                           total_pages=total_pages,
                           total_count=total_count)


@app.route('/admin/product/add', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_add_product():
    """Admin: Create an official CollegeMarket product listing."""
    db = get_db()
    categories = db.execute("SELECT * FROM categories ORDER BY is_active DESC, category_name ASC").fetchall()

    if request.method == 'POST':
        name = request.form.get('product_name', '').strip()
        category_id = request.form.get('category_id', '').strip()
        price_str = request.form.get('price', '').strip()
        condition = request.form.get('condition', 'New').strip()
        stock_str = request.form.get('stock_quantity', '1').strip()
        status = request.form.get('status', 'available').strip()
        is_featured = 1 if request.form.get('is_featured') == '1' else 0
        description = request.form.get('description', '').strip()

        errors = []
        if not name or len(name) < 3 or len(name) > 150:
            errors.append('Product name must be between 3 and 150 characters.')

        if not category_id.isdigit() or not db.execute(
            "SELECT 1 FROM categories WHERE category_id = ?", (int(category_id),)
        ).fetchone():
            errors.append('Please select a valid category.')

        price = 0.0
        try:
            price = float(price_str)
            if price <= 0:
                errors.append('Price must be greater than zero.')
        except ValueError:
            errors.append('Please enter a valid numeric price.')

        try:
            stock_quantity = int(stock_str)
            if stock_quantity < 1 or stock_quantity > 10000:
                errors.append('Available stock quantity must be between 1 and 10,000.')
        except ValueError:
            stock_quantity = 1
            errors.append('Available stock quantity must be a whole number.')

        if condition not in ('New', 'Like New', 'Good', 'Fair'):
            condition = 'New'
        if status not in ('available', 'sold'):
            status = 'available'

        uploaded_files = [
            f for f in (request.files.getlist('images') + request.files.getlist('image'))
            if f and f.filename
        ]
        saved_filenames = []
        if not errors:
            for file in uploaded_files[:5]:
                saved_name, err_msg = _save_uploaded_image(file, prefix='prod')
                if err_msg:
                    errors.append(err_msg)
                    break
                if saved_name:
                    saved_filenames.append(saved_name)

        if errors:
            for fn in saved_filenames:
                _delete_unused_image(db, fn)
            for err in errors:
                flash(err, 'danger')
            db.close()
            return render_template(
                'admin/product_form.html',
                mode='add',
                categories=categories,
                form_data=request.form,
            )

        primary_image = saved_filenames[0] if saved_filenames else 'default_product.png'
        cur = db.execute("""
            INSERT INTO products
                (seller_id, category_id, product_name, description, price, condition, image, status,
                 is_official, is_featured, stock_quantity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (session['user_id'], int(category_id), name, description, price, condition,
              primary_image, status, is_featured, stock_quantity))
        new_pid = cur.lastrowid

        for idx, fn in enumerate(saved_filenames or ['default_product.png']):
            db.execute(
                "INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, ?, ?)",
                (new_pid, fn, 1 if idx == 0 else 0)
            )
        db.commit()
        db.close()
        flash(f'Official CollegeMarket product "{name}" created successfully!', 'success')
        return redirect(url_for('admin_products'))

    db.close()
    return render_template('admin/product_form.html', mode='add', categories=categories, form_data={}, is_purchased=False)


@app.route('/admin/product/edit/<int:pid>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_product(pid):
    """Admin: Edit an official or student product listing, stock, status, and featured flag."""
    db = get_db()
    product = db.execute("""
        SELECT p.*, u.role as seller_role
        FROM products p
        JOIN users u ON p.seller_id = u.user_id
        WHERE p.product_id = ?
    """, (pid,)).fetchone()
    if not product:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('admin_products'))

    categories = db.execute("SELECT * FROM categories ORDER BY is_active DESC, category_name ASC").fetchall()
    gallery = db.execute(
        "SELECT * FROM product_images WHERE product_id = ? ORDER BY is_primary DESC, image_id ASC",
        (pid,)
    ).fetchall()

    if request.method == 'POST':
        name = request.form.get('product_name', '').strip()
        category_id = request.form.get('category_id', '').strip()
        price_str = request.form.get('price', '').strip()
        condition = request.form.get('condition', product['condition']).strip()
        stock_str = request.form.get('stock_quantity', str(product['stock_quantity'] or 1)).strip()
        status = request.form.get('status', product['status']).strip()
        is_featured = 1 if request.form.get('is_featured') == '1' else 0
        description = request.form.get('description', '').strip()

        if not name or len(name) < 3 or len(name) > 150:
            flash('Product name must be between 3 and 150 characters.', 'danger')
            db.close()
            return redirect(url_for('admin_edit_product', pid=pid))

        if not category_id.isdigit() or not db.execute(
            "SELECT 1 FROM categories WHERE category_id = ?", (int(category_id),)
        ).fetchone():
            flash('Please select a valid category.', 'danger')
            db.close()
            return redirect(url_for('admin_edit_product', pid=pid))

        try:
            price = float(price_str)
            if price <= 0:
                raise ValueError
        except ValueError:
            flash('Price must be greater than zero.', 'danger')
            db.close()
            return redirect(url_for('admin_edit_product', pid=pid))

        try:
            stock_quantity = int(stock_str)
            if stock_quantity < 1 or stock_quantity > 10000:
                raise ValueError
        except ValueError:
            flash('Available stock quantity must be between 1 and 10,000.', 'danger')
            db.close()
            return redirect(url_for('admin_edit_product', pid=pid))

        if condition not in ('New', 'Like New', 'Good', 'Fair'):
            condition = product['condition']
        if status not in ('available', 'sold'):
            status = product['status']
        if (
            product['status'] == 'sold'
            and status == 'available'
            and _has_active_purchase_order(db, pid)
            and request.form.get('confirm_relist') != '1'
        ):
            status = 'sold'
            flash(
                'Status remained "sold" because this product already has an active purchase order. Check "Confirm Intentional Relist" to make it available again.',
                'warning'
            )

        remove_ids = [int(x) for x in request.form.getlist('remove_images') if x.isdigit()]
        removed_filenames = []
        for img_row in gallery:
            if img_row['image_id'] in remove_ids:
                removed_filenames.append(img_row['filename'])
                db.execute("DELETE FROM product_images WHERE image_id = ? AND product_id = ?", (img_row['image_id'], pid))

        uploaded_files = [
            f for f in (request.files.getlist('images') + request.files.getlist('image'))
            if f and f.filename
        ]
        newly_saved = []
        for file in uploaded_files[:5]:
            saved_name, err_msg = _save_uploaded_image(file, prefix='prod')
            if err_msg:
                for fn in newly_saved:
                    _delete_unused_image(db, fn)
                db.rollback()
                db.close()
                flash(err_msg, 'danger')
                return redirect(url_for('admin_edit_product', pid=pid))
            if saved_name:
                newly_saved.append(saved_name)

        for fn in newly_saved:
            db.execute("INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, ?, 0)", (pid, fn))

        real_imgs = db.execute(
            "SELECT * FROM product_images WHERE product_id = ? AND filename != 'default_product.png' ORDER BY is_primary DESC, image_id ASC",
            (pid,)
        ).fetchall()
        if real_imgs:
            db.execute("DELETE FROM product_images WHERE product_id = ? AND filename = 'default_product.png'", (pid,))
            remaining = real_imgs
        else:
            remaining = db.execute("SELECT * FROM product_images WHERE product_id = ? ORDER BY image_id ASC", (pid,)).fetchall()
            if not remaining:
                db.execute("INSERT INTO product_images (product_id, filename, is_primary) VALUES (?, 'default_product.png', 1)", (pid,))
                remaining = db.execute("SELECT * FROM product_images WHERE product_id = ? ORDER BY image_id ASC", (pid,)).fetchall()

        primary_image = remaining[0]['filename']
        db.execute(
            "UPDATE product_images SET is_primary = CASE WHEN image_id = ? THEN 1 ELSE 0 END WHERE product_id = ?",
            (remaining[0]['image_id'], pid)
        )
        db.execute("""
            UPDATE products
            SET product_name = ?, category_id = ?, price = ?, condition = ?,
                stock_quantity = ?, status = ?, is_featured = ?, description = ?, image = ?
            WHERE product_id = ?
        """, (name, int(category_id), price, condition, stock_quantity, status, is_featured, description, primary_image, pid))
        db.commit()

        for fn in removed_filenames:
            _delete_unused_image(db, fn)
        if product['image'] != primary_image:
            _delete_unused_image(db, product['image'])

        db.close()
        flash(f'Product "{name}" updated successfully!', 'success')
        return redirect(url_for('admin_products'))

    is_purchased = _has_active_purchase_order(db, pid)
    db.close()
    return render_template('admin/product_form.html', mode='edit', product=product, categories=categories, gallery=gallery, is_purchased=is_purchased)


@app.route('/admin/product/toggle-featured/<int:pid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_featured(pid):
    """Admin: Toggle Featured badge on a product."""
    db = get_db()
    prod = db.execute("SELECT product_name, is_featured FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not prod:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('admin_products'))
    new_val = 0 if prod['is_featured'] else 1
    db.execute("UPDATE products SET is_featured = ? WHERE product_id = ?", (new_val, pid))
    db.commit()
    db.close()
    flash(f'"{prod["product_name"]}" {"marked as Featured" if new_val else "removed from Featured"}.', 'success')
    return redirect(_safe_next_url(request.referrer) or url_for('admin_products'))


@app.route('/admin/product/delete/<int:pid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_product(pid):
    """Admin: Delete a product listing and clean up unused images."""
    db = get_db()
    prod = db.execute("SELECT product_id, image FROM products WHERE product_id = ?", (pid,)).fetchone()
    if not prod:
        db.close()
        flash('Product not found.', 'danger')
        return redirect(url_for('admin_products'))
    _delete_product_and_images(db, pid, main_image=prod['image'])
    db.close()
    flash('Product deleted successfully.', 'info')
    return redirect(_safe_next_url(request.referrer) or url_for('admin_products'))


@app.route('/admin/categories', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_categories():
    """Admin: Manage Categories (add, edit, icon/image, active status toggle, safe delete)."""
    db = get_db()
    allowed_icons = {i[0] for i in CATEGORY_ICON_CHOICES}

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            cat_name = request.form.get('category_name', '').strip()
            cat_desc = request.form.get('description', '').strip()
            cat_icon = request.form.get('icon', 'fas fa-tag').strip()
            is_active = 1 if request.form.get('is_active', '1') == '1' else 0
            if cat_icon not in allowed_icons:
                cat_icon = 'fas fa-tag'

            if not cat_name:
                flash('Category name cannot be empty.', 'danger')
            elif len(cat_name) > 100:
                flash('Category name must be 100 characters or fewer.', 'danger')
            else:
                dup = db.execute(
                    "SELECT category_id FROM categories WHERE LOWER(category_name) = LOWER(?)",
                    (cat_name,)
                ).fetchone()
                if dup:
                    flash('A category with this name already exists.', 'danger')
                else:
                    cat_image = None
                    img_file = request.files.get('image')
                    if img_file and img_file.filename:
                        saved_name, err_msg = _save_uploaded_image(img_file, prefix='cat')
                        if err_msg:
                            flash(err_msg, 'danger')
                            db.close()
                            return redirect(url_for('admin_categories'))
                        cat_image = saved_name
                    try:
                        db.execute(
                            "INSERT INTO categories (category_name, description, icon, image, is_active) VALUES (?, ?, ?, ?, ?)",
                            (cat_name, cat_desc, cat_icon, cat_image, is_active)
                        )
                        db.commit()
                        flash(f'Category "{cat_name}" added.', 'success')
                    except sqlite3.IntegrityError:
                        db.rollback()
                        if cat_image:
                            _delete_unused_image(db, cat_image)
                        flash('A category with this name already exists.', 'danger')

        elif action == 'edit':
            cat_id_raw = request.form.get('category_id', '').strip()
            cat_name = request.form.get('category_name', '').strip()
            cat_desc = request.form.get('description', '').strip()
            cat_icon = request.form.get('icon', 'fas fa-tag').strip()
            is_active = 1 if request.form.get('is_active') == '1' else 0
            remove_image = request.form.get('remove_image') == '1'
            if cat_icon not in allowed_icons:
                cat_icon = 'fas fa-tag'

            if not cat_id_raw.isdigit():
                flash('Invalid category selected.', 'danger')
            elif not cat_name:
                flash('Category name cannot be empty.', 'danger')
            elif len(cat_name) > 100:
                flash('Category name must be 100 characters or fewer.', 'danger')
            else:
                cat_id = int(cat_id_raw)
                existing = db.execute("SELECT * FROM categories WHERE category_id = ?", (cat_id,)).fetchone()
                dup = db.execute(
                    "SELECT category_id FROM categories WHERE LOWER(category_name) = LOWER(?) AND category_id != ?",
                    (cat_name, cat_id)
                ).fetchone()
                if not existing:
                    flash('Category not found.', 'danger')
                elif dup:
                    flash('Another category with this name already exists.', 'danger')
                else:
                    old_image = existing['image']
                    new_image = None if remove_image else old_image
                    img_file = request.files.get('image')
                    if img_file and img_file.filename:
                        saved_name, err_msg = _save_uploaded_image(img_file, prefix='cat')
                        if err_msg:
                            flash(err_msg, 'danger')
                            db.close()
                            return redirect(url_for('admin_categories'))
                        new_image = saved_name
                    try:
                        db.execute("""
                            UPDATE categories
                            SET category_name = ?, description = ?, icon = ?, image = ?, is_active = ?
                            WHERE category_id = ?
                        """, (cat_name, cat_desc, cat_icon, new_image, is_active, cat_id))
                        db.commit()
                        if old_image and old_image != new_image:
                            _delete_unused_image(db, old_image)
                        flash(f'Category "{cat_name}" updated successfully.', 'success')
                    except sqlite3.IntegrityError:
                        db.rollback()
                        if new_image and new_image != old_image:
                            _delete_unused_image(db, new_image)
                        flash('Another category with this name already exists.', 'danger')

        elif action == 'toggle_status':
            cat_id_raw = request.form.get('category_id', '').strip()
            if cat_id_raw.isdigit():
                cat = db.execute("SELECT category_id, category_name, is_active FROM categories WHERE category_id = ?", (int(cat_id_raw),)).fetchone()
                if cat:
                    new_active = 0 if cat['is_active'] else 1
                    db.execute("UPDATE categories SET is_active = ? WHERE category_id = ?", (new_active, cat['category_id']))
                    db.commit()
                    flash(f'Category "{cat["category_name"]}" {"activated" if new_active else "deactivated"}.', 'success')

        elif action == 'delete':
            cat_id = request.form.get('category_id')
            count = db.execute("SELECT COUNT(*) as c FROM products WHERE category_id = ?", (cat_id,)).fetchone()['c']
            if count > 0:
                flash(f'Cannot delete category: {count} product(s) are currently assigned to it.', 'danger')
            else:
                old_cat = db.execute("SELECT image FROM categories WHERE category_id = ?", (cat_id,)).fetchone()
                db.execute("DELETE FROM categories WHERE category_id = ?", (cat_id,))
                db.commit()
                if old_cat and old_cat['image']:
                    _delete_unused_image(db, old_cat['image'])
                flash('Category deleted.', 'info')
        db.close()
        return redirect(url_for('admin_categories'))

    categories = db.execute("""
        SELECT c.*, COUNT(p.product_id) as product_count
        FROM categories c
        LEFT JOIN products p ON c.category_id = p.category_id
        GROUP BY c.category_id
        ORDER BY c.category_name ASC
    """).fetchall()
    db.close()
    return render_template('admin/categories.html', categories=categories, icon_choices=CATEGORY_ICON_CHOICES)


@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    """Admin: Manage, search, and filter all student orders (paginated)."""
    db = get_db()
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    per_page = 10

    where_sql = """
        FROM orders o
        JOIN users u ON o.buyer_id = u.user_id
        LEFT JOIN payments p ON o.order_id = p.order_id
        WHERE 1=1
    """
    params = []

    if search:
        clean_id = search.upper().replace('#ORD-', '').replace('ORD-', '').strip()
        where_sql += """
            AND (CAST(o.order_id AS TEXT) LIKE ?
              OR u.name LIKE ?
              OR u.email LIKE ?
              OR COALESCE(p.transaction_id, '') LIKE ?)
        """
        params.extend([f'%{clean_id}%', f'%{search}%', f'%{search}%', f'%{search}%'])

    if status in ADMIN_ALLOWED_ORDER_STATUSES:
        where_sql += " AND o.status = ?"
        params.append(status)

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    all_orders = db.execute(
        f"""
        SELECT o.*, u.name as buyer_name, u.email as buyer_email,
               p.payment_method, p.payment_mode, p.transaction_id, p.status as payment_status,
               (SELECT COUNT(*) FROM order_items oi WHERE oi.order_id = o.order_id) as total_items,
               (SELECT GROUP_CONCAT(pr.product_name || ' (x' || oi.quantity || ')', ', ')
                FROM order_items oi
                JOIN products pr ON oi.product_id = pr.product_id
                WHERE oi.order_id = o.order_id) as product_summary
        {where_sql}
        ORDER BY o.order_date DESC, o.order_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()
    return render_template('admin/orders.html',
                           orders=all_orders,
                           search=search,
                           selected_status=status,
                           page=page,
                           total_pages=total_pages,
                           total_count=total_count)


@app.route('/admin/order/update_status/<int:order_id>', methods=['POST'])
@login_required
@admin_required
def admin_update_order_status(order_id):
    """Admin: Update status of an order, handling cancellations and product availability."""
    new_status = request.form.get('status', '').strip()
    if new_status not in ADMIN_ALLOWED_ORDER_STATUSES:
        flash('Invalid order status selected.', 'danger')
        return redirect(url_for('admin_orders'))

    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        order = db.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,)).fetchone()
        if not order:
            db.rollback()
            db.close()
            flash('Order not found.', 'danger')
            return redirect(url_for('admin_orders'))

        old_status = order['status']
        if old_status == new_status:
            db.rollback()
            db.close()
            return redirect(url_for('admin_orders'))

        if new_status == 'Cancelled':
            db.execute("UPDATE orders SET status = 'Cancelled' WHERE order_id = ?", (order_id,))
            payment = db.execute("SELECT payment_method FROM payments WHERE order_id = ?", (order_id,)).fetchone()
            if payment:
                pay_status = 'Cancelled' if 'Cash' in (payment['payment_method'] or '') else 'Refunded'
                db.execute("UPDATE payments SET status = ? WHERE order_id = ?", (pay_status, order_id))
            if old_status in ('Confirmed', 'In Progress'):
                _restore_products_for_cancelled_order(db, order_id)
        elif old_status == 'Cancelled' and new_status in ACTIVE_ORDER_STATUSES:
            # Re-activating a cancelled order requires every product to still be available
            items = db.execute("""
                SELECT oi.product_id, p.product_name, p.status
                FROM order_items oi
                JOIN products p ON oi.product_id = p.product_id
                WHERE oi.order_id = ?
            """, (order_id,)).fetchall()
            unavailable = [i['product_name'] for i in items if i['status'] != 'available']
            if unavailable:
                db.rollback()
                db.close()
                flash(f"Cannot reactivate Order #{order_id}: item(s) already sold ({', '.join(unavailable)}).", 'danger')
                return redirect(url_for('admin_orders'))
            for i in items:
                db.execute("UPDATE products SET status = 'sold' WHERE product_id = ?", (i['product_id'],))
            db.execute("UPDATE orders SET status = ? WHERE order_id = ?", (new_status, order_id))
            db.execute("UPDATE payments SET status = 'Completed' WHERE order_id = ?", (order_id,))
        else:
            db.execute("UPDATE orders SET status = ? WHERE order_id = ?", (new_status, order_id))

        db.commit()
    except Exception:
        db.rollback()
        db.close()
        flash('Database error updating order status.', 'danger')
        return redirect(url_for('admin_orders'))

    db.close()
    flash(f'Order #{order_id} status updated to {new_status}.', 'success')
    return redirect(url_for('admin_orders'))


@app.route('/admin/payments')
@login_required
@admin_required
def admin_payments():
    """Admin: Inspect all demo payment transaction logs (including failed attempts without orders)."""
    db = get_db()
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    per_page = 12

    where_sql = """
        FROM payments p
        JOIN users u ON p.user_id = u.user_id
        LEFT JOIN orders o ON p.order_id = o.order_id
        WHERE 1=1
    """
    params = []

    if search:
        clean_id = search.upper().replace('#ORD-', '').replace('ORD-', '').strip()
        where_sql += """
            AND (p.transaction_id LIKE ?
              OR COALESCE(CAST(p.order_id AS TEXT), '') LIKE ?
              OR u.email LIKE ?
              OR u.name LIKE ?)
        """
        params.extend([f'%{search}%', f'%{clean_id}%', f'%{search}%', f'%{search}%'])

    if status in ('Completed', 'Failed', 'Refunded', 'Cancelled'):
        where_sql += " AND p.status = ?"
        params.append(status)

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    payments_list = db.execute(
        f"""
        SELECT p.*, u.name as buyer_name, u.email as buyer_email, o.status as order_status
        {where_sql}
        ORDER BY p.payment_date DESC, p.payment_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()

    return render_template(
        'admin/payments.html',
        payments=payments_list,
        search=search,
        selected_status=status,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
    )


@app.route('/admin/reviews')
@login_required
@admin_required
def admin_reviews():
    """Admin: Moderate student product reviews and ratings."""
    db = get_db()
    search = request.args.get('search', '').strip()
    rating_raw = request.args.get('rating', '').strip()
    per_page = 12

    where_sql = """
        FROM reviews r
        JOIN products p ON r.product_id = p.product_id
        JOIN users u ON r.user_id = u.user_id
        WHERE 1=1
    """
    params = []

    if search:
        where_sql += " AND (p.product_name LIKE ? OR u.name LIKE ? OR COALESCE(r.comment, '') LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])

    selected_rating = ''
    if rating_raw in ('1', '2', '3', '4', '5'):
        selected_rating = rating_raw
        where_sql += " AND r.rating = ?"
        params.append(int(rating_raw))

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    reviews_list = db.execute(
        f"""
        SELECT r.*, p.product_name, u.name as student_name, u.email as student_email
        {where_sql}
        ORDER BY r.review_date DESC, r.review_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()

    return render_template(
        'admin/reviews.html',
        reviews=reviews_list,
        search=search,
        selected_rating=selected_rating,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
    )


@app.route('/admin/review/delete/<int:rid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_review(rid):
    """Admin: Delete an inappropriate or spam review without deleting the product or student."""
    db = get_db()
    rev = db.execute("SELECT review_id FROM reviews WHERE review_id = ?", (rid,)).fetchone()
    if not rev:
        db.close()
        flash('Review not found.', 'danger')
        return redirect(url_for('admin_reviews'))

    db.execute("DELETE FROM reviews WHERE review_id = ?", (rid,))
    db.commit()
    db.close()
    flash(f'Review #{rid} has been deleted.', 'success')
    return redirect(url_for('admin_reviews'))


@app.route('/admin/reports')
@login_required
@admin_required
def admin_reports():
    """Admin: Review and resolve student reports of suspicious listings."""
    db = get_db()
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    per_page = 10

    where_sql = """
        FROM product_reports pr
        JOIN products p ON pr.product_id = p.product_id
        JOIN users rep ON pr.reporter_id = rep.user_id
        JOIN users seller ON p.seller_id = seller.user_id
        LEFT JOIN users rev ON pr.reviewed_by = rev.user_id
        WHERE 1=1
    """
    params = []

    if search:
        where_sql += """
            AND (p.product_name LIKE ?
              OR rep.name LIKE ?
              OR seller.name LIKE ?
              OR pr.reason LIKE ?)
        """
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%', f'%{search}%'])

    if status in REPORT_STATUSES:
        where_sql += " AND pr.status = ?"
        params.append(status)

    total_count = db.execute(f"SELECT COUNT(*) as cnt {where_sql}", params).fetchone()['cnt']
    page, total_pages, offset = _paginate(request.args.get('page', 1), per_page, total_count)

    reports_list = db.execute(
        f"""
        SELECT pr.*,
               p.product_name, p.price as product_price, p.status as product_status, p.image as product_image,
               rep.name as reporter_name, rep.email as reporter_email,
               seller.user_id as seller_id, seller.name as seller_name, seller.email as seller_email,
               rev.name as reviewer_name
        {where_sql}
        ORDER BY CASE pr.status WHEN 'Pending' THEN 0 WHEN 'Reviewed' THEN 1 ELSE 2 END ASC,
                 pr.created_at DESC, pr.report_id DESC
        LIMIT ? OFFSET ?
        """,
        params + [per_page, offset]
    ).fetchall()
    db.close()

    return render_template(
        'admin/reports.html',
        reports=reports_list,
        search=search,
        selected_status=status,
        report_statuses=REPORT_STATUSES,
        page=page,
        total_pages=total_pages,
        total_count=total_count,
    )


@app.route('/admin/report/update/<int:report_id>', methods=['POST'])
@login_required
@admin_required
def admin_update_report(report_id):
    """Admin: Update a report status/action note or remove an inappropriate product listing."""
    db = get_db()
    report = db.execute("""
        SELECT pr.*, p.product_name, p.image as product_image
        FROM product_reports pr
        JOIN products p ON pr.product_id = p.product_id
        WHERE pr.report_id = ?
    """, (report_id,)).fetchone()

    if not report:
        db.close()
        flash('Report not found.', 'danger')
        return redirect(url_for('admin_reports'))

    remove_product = request.form.get('remove_product', '') == '1'
    if remove_product:
        prod_name = report['product_name']
        _delete_product_and_images(db, report['product_id'], main_image=report['product_image'])
        db.close()
        flash(f'Listing "{prod_name}" was removed and related report #{report_id} was closed.', 'success')
        return redirect(url_for('admin_reports'))

    new_status = request.form.get('status', '').strip()
    admin_action = request.form.get('admin_action', '').strip()
    if new_status not in REPORT_STATUSES:
        db.close()
        flash('Invalid report status selected.', 'danger')
        return redirect(url_for('admin_reports'))

    if len(admin_action) > 500:
        db.close()
        flash('Admin action note must be 500 characters or fewer.', 'danger')
        return redirect(url_for('admin_reports'))

    db.execute("""
        UPDATE product_reports
        SET status = ?, admin_action = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP
        WHERE report_id = ?
    """, (new_status, admin_action or None, session['user_id'], report_id))
    db.commit()
    db.close()
    flash(f'Report #{report_id} updated to {new_status}.', 'success')
    return redirect(url_for('admin_reports'))


# ─────────────────────────────────────────────────────────────
# ADMIN CONTENT MANAGEMENT: OFFERS, ANNOUNCEMENTS, BANNERS & MEETUP LOCATIONS
# ─────────────────────────────────────────────────────────────
@app.route('/admin/offers-announcements')
@login_required
@admin_required
def admin_offers_announcements():
    """Admin: Manage campus announcements and informational promotional offers."""
    db = get_db()
    announcements = db.execute(
        "SELECT * FROM announcements ORDER BY created_at DESC, announcement_id DESC"
    ).fetchall()
    offers = db.execute(
        "SELECT * FROM offers ORDER BY created_at DESC, offer_id DESC"
    ).fetchall()
    db.close()
    return render_template('admin/offers_announcements.html', announcements=announcements, offers=offers)


@app.route('/admin/announcement/save', methods=['POST'])
@login_required
@admin_required
def admin_save_announcement():
    """Admin: Create or update a campus announcement."""
    ann_id_raw = request.form.get('announcement_id', '').strip()
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    start_date, start_err = _parse_optional_date(request.form.get('start_date'))
    end_date, end_err = _parse_optional_date(request.form.get('end_date'))
    is_published = 1 if request.form.get('is_published') == '1' else 0
    remove_image = request.form.get('remove_image') == '1'

    if not title or len(title) > 150:
        flash('Announcement title is required and must be 150 characters or fewer.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if len(description) > 2000:
        flash('Announcement description must be 2000 characters or fewer.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if start_err or end_err:
        flash(start_err or end_err, 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if start_date and end_date and start_date > end_date:
        flash('Announcement start date cannot be after end date.', 'danger')
        return redirect(url_for('admin_offers_announcements'))

    db = get_db()
    existing = None
    if ann_id_raw:
        if not ann_id_raw.isdigit():
            db.close()
            flash('Invalid announcement selected.', 'danger')
            return redirect(url_for('admin_offers_announcements'))
        existing = db.execute("SELECT * FROM announcements WHERE announcement_id = ?", (int(ann_id_raw),)).fetchone()
        if not existing:
            db.close()
            flash('Announcement not found.', 'danger')
            return redirect(url_for('admin_offers_announcements'))

    old_image = existing['image'] if existing else None
    new_image = None if remove_image else old_image
    img_file = request.files.get('image')
    if img_file and img_file.filename:
        saved_name, err_msg = _save_uploaded_image(img_file, prefix='ann')
        if err_msg:
            db.close()
            flash(err_msg, 'danger')
            return redirect(url_for('admin_offers_announcements'))
        new_image = saved_name

    if existing:
        db.execute("""
            UPDATE announcements
            SET title = ?, description = ?, image = ?, start_date = ?, end_date = ?, is_published = ?
            WHERE announcement_id = ?
        """, (title, description, new_image, start_date, end_date, is_published, existing['announcement_id']))
        msg = f'Announcement "{title}" updated.'
    else:
        db.execute("""
            INSERT INTO announcements (title, description, image, start_date, end_date, is_published, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, description, new_image, start_date, end_date, is_published, session['user_id']))
        msg = f'Announcement "{title}" created.'

    db.commit()
    if old_image and old_image != new_image:
        _delete_unused_image(db, old_image)
    db.close()
    flash(msg, 'success')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/announcement/toggle/<int:aid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_announcement(aid):
    """Admin: Publish or unpublish an announcement."""
    db = get_db()
    row = db.execute("SELECT announcement_id, title, is_published FROM announcements WHERE announcement_id = ?", (aid,)).fetchone()
    if not row:
        db.close()
        flash('Announcement not found.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    new_state = 0 if row['is_published'] else 1
    db.execute("UPDATE announcements SET is_published = ? WHERE announcement_id = ?", (new_state, aid))
    db.commit()
    db.close()
    flash(f'Announcement "{row["title"]}" {"published" if new_state else "unpublished"}.', 'success')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/announcement/delete/<int:aid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_announcement(aid):
    """Admin: Delete an announcement and clean up its image."""
    db = get_db()
    row = db.execute("SELECT image FROM announcements WHERE announcement_id = ?", (aid,)).fetchone()
    if not row:
        db.close()
        flash('Announcement not found.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    db.execute("DELETE FROM announcements WHERE announcement_id = ?", (aid,))
    db.commit()
    if row['image']:
        _delete_unused_image(db, row['image'])
    db.close()
    flash('Announcement deleted.', 'info')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/offer/save', methods=['POST'])
@login_required
@admin_required
def admin_save_offer():
    """Admin: Create or update an informational promotional offer."""
    offer_id_raw = request.form.get('offer_id', '').strip()
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    discount_type = request.form.get('discount_type', 'percentage').strip()
    discount_val_raw = request.form.get('discount_value', '0').strip()
    start_date, start_err = _parse_optional_date(request.form.get('start_date'))
    expiry_date, exp_err = _parse_optional_date(request.form.get('expiry_date'))
    is_active = 1 if request.form.get('is_active') == '1' else 0

    if not title or len(title) > 150:
        flash('Offer title is required and must be 150 characters or fewer.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if len(description) > 2000:
        flash('Offer description must be 2000 characters or fewer.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if discount_type not in ('percentage', 'fixed'):
        flash('Invalid discount type selected.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    try:
        discount_value = float(discount_val_raw)
        if discount_value < 0 or (discount_type == 'percentage' and discount_value > 100):
            raise ValueError
    except ValueError:
        flash('Discount value must be a valid positive number (0-100 for percentage).', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if start_err or exp_err:
        flash(start_err or exp_err, 'danger')
        return redirect(url_for('admin_offers_announcements'))
    if start_date and expiry_date and start_date > expiry_date:
        flash('Offer start date cannot be after expiry date.', 'danger')
        return redirect(url_for('admin_offers_announcements'))

    db = get_db()
    if offer_id_raw:
        if not offer_id_raw.isdigit():
            db.close()
            flash('Invalid offer selected.', 'danger')
            return redirect(url_for('admin_offers_announcements'))
        existing = db.execute("SELECT offer_id FROM offers WHERE offer_id = ?", (int(offer_id_raw),)).fetchone()
        if not existing:
            db.close()
            flash('Offer not found.', 'danger')
            return redirect(url_for('admin_offers_announcements'))
        db.execute("""
            UPDATE offers
            SET title = ?, description = ?, discount_type = ?, discount_value = ?,
                start_date = ?, expiry_date = ?, is_active = ?
            WHERE offer_id = ?
        """, (title, description, discount_type, discount_value, start_date, expiry_date, is_active, int(offer_id_raw)))
        msg = f'Offer "{title}" updated.'
    else:
        db.execute("""
            INSERT INTO offers (title, description, discount_type, discount_value, start_date, expiry_date, is_active, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, description, discount_type, discount_value, start_date, expiry_date, is_active, session['user_id']))
        msg = f'Offer "{title}" created.'

    db.commit()
    db.close()
    flash(msg, 'success')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/offer/toggle/<int:oid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_offer(oid):
    """Admin: Activate or deactivate an offer."""
    db = get_db()
    row = db.execute("SELECT offer_id, title, is_active FROM offers WHERE offer_id = ?", (oid,)).fetchone()
    if not row:
        db.close()
        flash('Offer not found.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    new_state = 0 if row['is_active'] else 1
    db.execute("UPDATE offers SET is_active = ? WHERE offer_id = ?", (new_state, oid))
    db.commit()
    db.close()
    flash(f'Offer "{row["title"]}" {"activated" if new_state else "deactivated"}.', 'success')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/offer/delete/<int:oid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_offer(oid):
    """Admin: Delete a promotional offer."""
    db = get_db()
    row = db.execute("SELECT offer_id FROM offers WHERE offer_id = ?", (oid,)).fetchone()
    if not row:
        db.close()
        flash('Offer not found.', 'danger')
        return redirect(url_for('admin_offers_announcements'))
    db.execute("DELETE FROM offers WHERE offer_id = ?", (oid,))
    db.commit()
    db.close()
    flash('Offer deleted.', 'info')
    return redirect(url_for('admin_offers_announcements'))


@app.route('/admin/banners')
@login_required
@admin_required
def admin_banners():
    """Admin: Manage Homepage Promotional Banners."""
    db = get_db()
    banners = db.execute(
        "SELECT * FROM homepage_banners ORDER BY display_order ASC, banner_id DESC"
    ).fetchall()
    db.close()
    return render_template('admin/banners.html', banners=banners)


@app.route('/admin/banner/save', methods=['POST'])
@login_required
@admin_required
def admin_save_banner():
    """Admin: Create or update a homepage promotional banner."""
    banner_id_raw = request.form.get('banner_id', '').strip()
    title = request.form.get('title', '').strip()
    subtitle = request.form.get('subtitle', '').strip()
    button_text = request.form.get('button_text', '').strip()
    button_link, link_err = _validate_safe_banner_link(request.form.get('button_link'))
    display_order_raw = request.form.get('display_order', '1').strip()
    start_date, start_err = _parse_optional_date(request.form.get('start_date'))
    end_date, end_err = _parse_optional_date(request.form.get('end_date'))
    is_active = 1 if request.form.get('is_active') == '1' else 0
    remove_image = request.form.get('remove_image') == '1'

    if not title or len(title) > 150:
        flash('Banner title is required and must be 150 characters or fewer.', 'danger')
        return redirect(url_for('admin_banners'))
    if len(subtitle) > 500:
        flash('Banner subtitle must be 500 characters or fewer.', 'danger')
        return redirect(url_for('admin_banners'))
    if len(button_text) > 60:
        flash('Button text must be 60 characters or fewer.', 'danger')
        return redirect(url_for('admin_banners'))
    if link_err:
        flash(link_err, 'danger')
        return redirect(url_for('admin_banners'))
    if start_err or end_err:
        flash(start_err or end_err, 'danger')
        return redirect(url_for('admin_banners'))
    if start_date and end_date and start_date > end_date:
        flash('Banner start date cannot be after end date.', 'danger')
        return redirect(url_for('admin_banners'))
    try:
        display_order = max(0, min(999, int(display_order_raw)))
    except ValueError:
        flash('Display order must be a valid integer.', 'danger')
        return redirect(url_for('admin_banners'))

    db = get_db()
    existing = None
    if banner_id_raw:
        if not banner_id_raw.isdigit():
            db.close()
            flash('Invalid banner selected.', 'danger')
            return redirect(url_for('admin_banners'))
        existing = db.execute("SELECT * FROM homepage_banners WHERE banner_id = ?", (int(banner_id_raw),)).fetchone()
        if not existing:
            db.close()
            flash('Banner not found.', 'danger')
            return redirect(url_for('admin_banners'))

    old_image = existing['image'] if existing else None
    new_image = None if remove_image else old_image
    img_file = request.files.get('image')
    if img_file and img_file.filename:
        saved_name, err_msg = _save_uploaded_image(img_file, prefix='banner')
        if err_msg:
            db.close()
            flash(err_msg, 'danger')
            return redirect(url_for('admin_banners'))
        new_image = saved_name

    if existing:
        db.execute("""
            UPDATE homepage_banners
            SET title = ?, subtitle = ?, button_text = ?, button_link = ?, image = ?,
                display_order = ?, start_date = ?, end_date = ?, is_active = ?
            WHERE banner_id = ?
        """, (title, subtitle, button_text or None, button_link or None, new_image,
              display_order, start_date, end_date, is_active, existing['banner_id']))
        msg = f'Banner "{title}" updated.'
    else:
        db.execute("""
            INSERT INTO homepage_banners
                (title, subtitle, button_text, button_link, image, display_order, start_date, end_date, is_active, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (title, subtitle, button_text or None, button_link or None, new_image,
              display_order, start_date, end_date, is_active, session['user_id']))
        msg = f'Banner "{title}" created.'

    db.commit()
    if old_image and old_image != new_image:
        _delete_unused_image(db, old_image)
    db.close()
    flash(msg, 'success')
    return redirect(url_for('admin_banners'))


@app.route('/admin/banner/toggle/<int:bid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_banner(bid):
    """Admin: Enable or disable a homepage banner."""
    db = get_db()
    row = db.execute("SELECT banner_id, title, is_active FROM homepage_banners WHERE banner_id = ?", (bid,)).fetchone()
    if not row:
        db.close()
        flash('Banner not found.', 'danger')
        return redirect(url_for('admin_banners'))
    new_state = 0 if row['is_active'] else 1
    db.execute("UPDATE homepage_banners SET is_active = ? WHERE banner_id = ?", (new_state, bid))
    db.commit()
    db.close()
    flash(f'Banner "{row["title"]}" {"enabled" if new_state else "disabled"}.', 'success')
    return redirect(url_for('admin_banners'))


@app.route('/admin/banner/delete/<int:bid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_banner(bid):
    """Admin: Delete a homepage banner and clean up its image."""
    db = get_db()
    row = db.execute("SELECT image FROM homepage_banners WHERE banner_id = ?", (bid,)).fetchone()
    if not row:
        db.close()
        flash('Banner not found.', 'danger')
        return redirect(url_for('admin_banners'))
    db.execute("DELETE FROM homepage_banners WHERE banner_id = ?", (bid,))
    db.commit()
    if row['image']:
        _delete_unused_image(db, row['image'])
    db.close()
    flash('Banner deleted.', 'info')
    return redirect(url_for('admin_banners'))


@app.route('/admin/meetup-locations')
@login_required
@admin_required
def admin_meetup_locations():
    """Admin: Manage approved campus meetup points."""
    db = get_db()
    locations = db.execute(
        "SELECT * FROM meetup_locations ORDER BY is_active DESC, location_name ASC"
    ).fetchall()
    db.close()
    return render_template('admin/meetup_locations.html', locations=locations)


@app.route('/admin/meetup-location/save', methods=['POST'])
@login_required
@admin_required
def admin_save_meetup_location():
    """Admin: Create or update an approved campus meetup location."""
    loc_id_raw = request.form.get('location_id', '').strip()
    location_name = request.form.get('location_name', '').strip()
    campus_building = request.form.get('campus_building', '').strip()
    description = request.form.get('description', '').strip()
    is_active = 1 if request.form.get('is_active') == '1' else 0

    if not location_name or len(location_name) > 150:
        flash('Location name is required and must be 150 characters or fewer.', 'danger')
        return redirect(url_for('admin_meetup_locations'))
    if len(campus_building) > 120:
        flash('Campus / Building name must be 120 characters or fewer.', 'danger')
        return redirect(url_for('admin_meetup_locations'))
    if len(description) > 500:
        flash('Location description must be 500 characters or fewer.', 'danger')
        return redirect(url_for('admin_meetup_locations'))

    db = get_db()
    if loc_id_raw:
        if not loc_id_raw.isdigit():
            db.close()
            flash('Invalid meetup location selected.', 'danger')
            return redirect(url_for('admin_meetup_locations'))
        loc_id = int(loc_id_raw)
        existing = db.execute("SELECT location_id FROM meetup_locations WHERE location_id = ?", (loc_id,)).fetchone()
        dup = db.execute(
            "SELECT location_id FROM meetup_locations WHERE LOWER(location_name) = LOWER(?) AND location_id != ?",
            (location_name, loc_id)
        ).fetchone()
        if not existing:
            db.close()
            flash('Meetup location not found.', 'danger')
            return redirect(url_for('admin_meetup_locations'))
        if dup:
            db.close()
            flash('Another meetup location with this name already exists.', 'danger')
            return redirect(url_for('admin_meetup_locations'))
        db.execute("""
            UPDATE meetup_locations
            SET location_name = ?, campus_building = ?, description = ?, is_active = ?
            WHERE location_id = ?
        """, (location_name, campus_building or None, description or None, is_active, loc_id))
        msg = f'Meetup location "{location_name}" updated.'
    else:
        dup = db.execute(
            "SELECT location_id FROM meetup_locations WHERE LOWER(location_name) = LOWER(?)",
            (location_name,)
        ).fetchone()
        if dup:
            db.close()
            flash('A meetup location with this name already exists.', 'danger')
            return redirect(url_for('admin_meetup_locations'))
        db.execute("""
            INSERT INTO meetup_locations (location_name, campus_building, description, is_active)
            VALUES (?, ?, ?, ?)
        """, (location_name, campus_building or None, description or None, is_active))
        msg = f'Meetup location "{location_name}" added.'

    db.commit()
    db.close()
    flash(msg, 'success')
    return redirect(url_for('admin_meetup_locations'))


@app.route('/admin/meetup-location/toggle/<int:lid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_meetup_location(lid):
    """Admin: Activate or deactivate an approved meetup location."""
    db = get_db()
    row = db.execute("SELECT location_id, location_name, is_active FROM meetup_locations WHERE location_id = ?", (lid,)).fetchone()
    if not row:
        db.close()
        flash('Meetup location not found.', 'danger')
        return redirect(url_for('admin_meetup_locations'))
    new_state = 0 if row['is_active'] else 1
    db.execute("UPDATE meetup_locations SET is_active = ? WHERE location_id = ?", (new_state, lid))
    db.commit()
    db.close()
    flash(f'Meetup location "{row["location_name"]}" {"activated" if new_state else "deactivated"}.', 'success')
    return redirect(url_for('admin_meetup_locations'))


@app.route('/admin/meetup-location/delete/<int:lid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_meetup_location(lid):
    """Admin: Delete a meetup location (historical orders keep their saved meetup_point text)."""
    db = get_db()
    row = db.execute("SELECT location_id FROM meetup_locations WHERE location_id = ?", (lid,)).fetchone()
    if not row:
        db.close()
        flash('Meetup location not found.', 'danger')
        return redirect(url_for('admin_meetup_locations'))
    db.execute("DELETE FROM meetup_locations WHERE location_id = ?", (lid,))
    db.commit()
    db.close()
    flash('Meetup location deleted. Historical order records remain preserved.', 'info')
    return redirect(url_for('admin_meetup_locations'))


# ─────────────────────────────────────────────────────────────
# 12. RUN APP
# ─────────────────────────────────────────────────────────────
if __name__ == '__main__':
    seed_db()
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() in ('true', '1', 'yes')
    print("\n=======================================================")
    print(" Digital Marketplace for College Students")
    print(" Running at: http://127.0.0.1:5000")
    print("=======================================================\n")
    app.run(debug=debug_mode, port=5000)
