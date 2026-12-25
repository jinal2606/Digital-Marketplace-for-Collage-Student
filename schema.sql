-- Digital Marketplace for College Students
-- Database Schema according to Corrected Data Dictionary & ER Diagram

PRAGMA foreign_keys = ON;

-- 1. Users Table (Role differentiates Student & Admin; passwords stored as hash; email verification flag)
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(120) NOT NULL UNIQUE,
    password      VARCHAR(255) NOT NULL,
    phone         VARCHAR(20),
    profile       VARCHAR(255) DEFAULT 'default_avatar.png',
    role          VARCHAR(20) NOT NULL DEFAULT 'Student' CHECK (role IN ('Student', 'Admin')),
    is_active     INTEGER NOT NULL DEFAULT 1,
    is_verified   INTEGER NOT NULL DEFAULT 1,
    department    VARCHAR(100),
    semester      VARCHAR(30),
    academic_year VARCHAR(30),
    hostel_block  VARCHAR(100),
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. Categories Table
CREATE TABLE IF NOT EXISTS categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    description   TEXT,
    icon          VARCHAR(80) DEFAULT 'fas fa-tag',
    image         VARCHAR(255),
    is_active     INTEGER NOT NULL DEFAULT 1
);

-- 3. Products Table (seller_id -> users, category_id -> categories)
CREATE TABLE IF NOT EXISTS products (
    product_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name   VARCHAR(150) NOT NULL,
    description    TEXT,
    price          DECIMAL(10, 2) NOT NULL CHECK (price >= 0),
    condition      VARCHAR(50) NOT NULL DEFAULT 'Good',
    image          VARCHAR(255) DEFAULT 'default_product.png',
    seller_id      INTEGER NOT NULL,
    category_id    INTEGER NOT NULL,
    status         VARCHAR(20) NOT NULL DEFAULT 'available' CHECK (status IN ('available', 'sold')),
    is_official    INTEGER NOT NULL DEFAULT 0,
    is_featured    INTEGER NOT NULL DEFAULT 0,
    stock_quantity INTEGER NOT NULL DEFAULT 1 CHECK (stock_quantity >= 1),
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (seller_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE RESTRICT
);

-- 4. Cart Table (User's active cart)
CREATE TABLE IF NOT EXISTS cart (
    cart_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL UNIQUE,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 5. Cart_Item Table (Individual line items inside Cart)
CREATE TABLE IF NOT EXISTS cart_items (
    cart_item_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    cart_id       INTEGER NOT NULL,
    product_id    INTEGER NOT NULL,
    quantity      INTEGER NOT NULL DEFAULT 1 CHECK (quantity >= 1),
    added_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cart_id) REFERENCES cart(cart_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    UNIQUE(cart_id, product_id)
);

-- 6. Orders Table (buyer_id -> users)
CREATE TABLE IF NOT EXISTS orders (
    order_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    buyer_id      INTEGER NOT NULL,
    total_amount  DECIMAL(10, 2) NOT NULL CHECK (total_amount >= 0),
    meetup_point  VARCHAR(150) DEFAULT 'Central Library Lawn',
    delivery_note TEXT,
    order_date    DATETIME DEFAULT CURRENT_TIMESTAMP,
    status        VARCHAR(30) NOT NULL DEFAULT 'Confirmed',
    FOREIGN KEY (buyer_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- 7. Order_Item Table (Individual items purchased in an order)
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id          INTEGER NOT NULL,
    product_id        INTEGER NOT NULL,
    quantity          INTEGER NOT NULL DEFAULT 1 CHECK (quantity >= 1),
    price_at_purchase DECIMAL(10, 2) NOT NULL CHECK (price_at_purchase >= 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 8. Wishlist Table (Directly links User and Product)
CREATE TABLE IF NOT EXISTS wishlist (
    wishlist_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    product_id    INTEGER NOT NULL,
    added_date    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    UNIQUE(user_id, product_id)
);

-- 9. Reviews Table (Directly links User and Product, NOT Wishlist)
CREATE TABLE IF NOT EXISTS reviews (
    review_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    product_id    INTEGER NOT NULL,
    rating        INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment       TEXT,
    review_date   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 10. Messages Table (Connects to User via sender_id and receiver_id, optional product context)
CREATE TABLE IF NOT EXISTS messages (
    message_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id     INTEGER NOT NULL,
    receiver_id   INTEGER NOT NULL,
    product_id    INTEGER,
    message       TEXT NOT NULL,
    sent_date     DATETIME DEFAULT CURRENT_TIMESTAMP,
    status        VARCHAR(20) NOT NULL DEFAULT 'unread' CHECK (status IN ('unread', 'read')),
    FOREIGN KEY (sender_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE SET NULL
);

-- 11. Payments Table (Tracks both Completed and Failed payment attempts safely)
CREATE TABLE IF NOT EXISTS payments (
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

CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_order_id_unique
ON payments(order_id) WHERE order_id IS NOT NULL;

-- 13. Product Images Table (Multiple photos per product)
CREATE TABLE IF NOT EXISTS product_images (
    image_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id  INTEGER NOT NULL,
    filename    VARCHAR(255) NOT NULL,
    is_primary  INTEGER NOT NULL DEFAULT 0,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
);

-- 12. Email OTP Verifications (Stores temporary registration/login OTP data securely)
CREATE TABLE IF NOT EXISTS email_otp (
    otp_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email               VARCHAR(120) NOT NULL UNIQUE,
    otp_hash            VARCHAR(255) NOT NULL,
    name                VARCHAR(100) NOT NULL,
    password_hash       VARCHAR(255) NOT NULL,
    phone               VARCHAR(20),
    role                VARCHAR(20) NOT NULL DEFAULT 'Student',
    purpose             VARCHAR(20) NOT NULL DEFAULT 'signup',
    attempts            INTEGER NOT NULL DEFAULT 0,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    expires_at          DATETIME NOT NULL,
    resend_available_at DATETIME NOT NULL
);

-- 14. Product Reports Table (Student reporting of suspicious or inappropriate listings)
CREATE TABLE IF NOT EXISTS product_reports (
    report_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id   INTEGER NOT NULL,
    reporter_id  INTEGER NOT NULL,
    reason       VARCHAR(100) NOT NULL,
    description  TEXT,
    status       VARCHAR(30) NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Reviewed', 'Resolved')),
    admin_action TEXT,
    reviewed_by  INTEGER,
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    reviewed_at  DATETIME,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE,
    FOREIGN KEY (reporter_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_product_reports_active
ON product_reports(product_id, reporter_id) WHERE status IN ('Pending', 'Reviewed');

-- 15. Campus Announcements Table (Admin Content Management)
CREATE TABLE IF NOT EXISTS announcements (
    announcement_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title           VARCHAR(150) NOT NULL,
    description     TEXT,
    image           VARCHAR(255),
    start_date      DATE,
    end_date        DATE,
    is_published    INTEGER NOT NULL DEFAULT 1,
    created_by      INTEGER,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_announcements_published
ON announcements(is_published, start_date, end_date);

-- 16. Promotional Offers Table (Informational Admin Offers)
CREATE TABLE IF NOT EXISTS offers (
    offer_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title          VARCHAR(150) NOT NULL,
    description    TEXT,
    discount_type  VARCHAR(20) NOT NULL DEFAULT 'percentage' CHECK (discount_type IN ('percentage', 'fixed')),
    discount_value DECIMAL(10, 2) NOT NULL DEFAULT 0 CHECK (discount_value >= 0),
    start_date     DATE,
    expiry_date    DATE,
    is_active      INTEGER NOT NULL DEFAULT 1,
    created_by     INTEGER,
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_offers_active
ON offers(is_active, start_date, expiry_date);

-- 17. Homepage Banners Table (Promotional Hero/Carousel Banners)
CREATE TABLE IF NOT EXISTS homepage_banners (
    banner_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    title         VARCHAR(150) NOT NULL,
    subtitle      TEXT,
    button_text   VARCHAR(60),
    button_link   VARCHAR(255),
    image         VARCHAR(255),
    display_order INTEGER NOT NULL DEFAULT 1,
    start_date    DATE,
    end_date      DATE,
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_by    INTEGER,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_homepage_banners_active
ON homepage_banners(is_active, display_order);

-- 18. Approved Campus Meetup Locations Table
CREATE TABLE IF NOT EXISTS meetup_locations (
    location_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    location_name   VARCHAR(150) NOT NULL UNIQUE,
    description     TEXT,
    campus_building VARCHAR(120),
    is_active       INTEGER NOT NULL DEFAULT 1,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_meetup_locations_active
ON meetup_locations(is_active, location_name);
