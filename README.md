
# Digital Marketplace for College Students

A peer-to-peer web marketplace designed for college students to buy and sell textbooks, scientific calculators, stationery, engineering drawing kits, lab equipment, and campus apparel.

Built strictly according to the **Corrected Data Dictionary**, **ER Diagram**, and **System Flow Diagram**.

---

## 📌 Database Design Implementation (All 12 Updates Completed)

1. **User.role for Student & Admin**:
   - Single unified `users` table with `role` column (`'Student'` or `'Admin'`). No separate Admin table.
2. **Password Hashing**:
   - Stored using `werkzeug.security` (`generate_password_hash` and `check_password_hash`).
3. **INTEGER Primary Keys & Foreign Keys**:
   - `INTEGER PRIMARY KEY AUTOINCREMENT` used across all 11 tables with foreign key enforcement (`PRAGMA foreign_keys = ON`).
4. **Product.seller_id**:
   - Foreign key referencing `users(user_id)`.
5. **Product.category_id**:
   - Foreign key referencing `categories(category_id)`.
6. **Separate Cart & Cart_Item Tables**:
   - `cart`: (`cart_id` PK, `user_id` FK -> `users`).
   - `cart_items`: (`cart_item_id` PK, `cart_id` FK -> `cart`, `product_id` FK -> `products`, `quantity`).
7. **Separate Order & Order_Item Tables**:
   - `orders`: (`order_id` PK, `buyer_id` FK -> `users`, `total_amount`, `order_date`, `status`).
   - `order_items`: (`order_item_id` PK, `order_id` FK -> `orders`, `product_id` FK -> `products`, `quantity`, `price_at_purchase`).
8. **Preserved Core Tables**:
   - `wishlist`, `messages`, `reviews`, `categories`, and `payments`.
9. **Review Direct Connection**:
   - Directly links to `users(user_id)` and `products(product_id)`, **NOT** to `wishlist`.
10. **Message Direct Connection**:
    - Connects users via `sender_id` (FK -> `users`) and `receiver_id` (FK -> `users`).
11. **Payment Direct Connection**:
    - Connects directly to `orders(order_id)`.
12. **Corrected Buy & Sell Branches (System Flow Diagram)**:
    - **Buy Branch**: Search / Filter Products &rarr; Product Found? (Yes: View Details &rarr; Add to Cart & Checkout &rarr; Payment Demo &rarr; Create Order & Update Product Status to 'sold'; No: Search Again loop) &rarr; Update Database.
    - **Sell Branch**: Enter Product Details &rarr; Validate / Verify Details &rarr; Product Posted &amp; Listed &rarr; Update Product Database.

---

## 📧 Email OTP Verification System

During user registration, an email containing a 6-digit One-Time Password (OTP) is sent to verify student authenticity before account creation:

1. **Registration Form**: Student enters Name, Email, Password, Confirm Password, and optional contact info.
2. **6-Digit Cryptographic OTP**: Generated using `secrets.SystemRandom()` and hashed with `generate_password_hash` in the database.
3. **Professional HTML Email**: Sent via SMTP (e.g. Gmail) containing website name, expiration notice (5 minutes), and security warning.
4. **5-Minute Expiration**: Automatically rejects expired codes with a live countdown timer on the verification page.
5. **30-Second Resend Cooldown**: Prevents spam by disabling resend until cooldown expires.
6. **5-Attempt Brute Force Protection**: Exceeding 5 incorrect attempts invalidates the session and prompts re-registration.
7. **Account Creation on Verification**: User account and initial cart are only created once the OTP is verified.
8. **Login Protection**: Unverified accounts cannot log in until verification is complete.

### Setting Up Real Gmail SMTP

Create or update your `.env` file:
```env
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-college-email@gmail.com
MAIL_PASSWORD=your-16-character-app-password
OTP_MOCK_DELIVERY=False
```
> **Note on Gmail**: Use an **App Password** from Google Account Settings (Security &rarr; 2-Step Verification &rarr; App Passwords), NOT your normal login password.

---

## 🚀 Quick Start Guide

### 1. Install Requirements
```bash
pip install -r requirements.txt
```

### 2. Initialize Database & Seed Sample Data
```bash
python database.py
```

### 3. Run Application
```bash
python app.py
```
Visit: `http://127.0.0.1:5000`

---

## 🔑 Demo Accounts

| Role | Email | Password |
|---|---|---|
| **Admin** | `admin@college.com` | `admin123` |
| **Student (Seller)** | `rahul@college.com` | `rahul123` |
| **Student (Buyer)** | `priya@college.com` | `priya123` |
| **Student** | `kiran@college.com` | `kiran123` |
| **Student** | `aman@college.com` | `aman123` |

---

## 🧪 Verification & Unit Testing

Run the automated test suite verifying all 12 schema points and workflows:
```bash
python test_marketplace.py
```
All 8 test suites pass:
```
Ran 8 tests in ~3.5s
OK
```
# Digital-Marketplace-for-Collage-Student
A web-based Digital Marketplace for College Students to buy, sell, and exchange used books and other college-related items easily and securely.

