import os
import re
import smtplib
import ssl
import logging
import socket
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from datetime import datetime

# ─────────────────────────────────────────────────────────────
# Logger — masks passwords/OTPs; never prints them
# ─────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger('EmailService')

_DEFAULT_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')

_PLACEHOLDER_VALUES = {
    'your-college-email@gmail.com',
    'your-actual-email@gmail.com',
    'your-email@gmail.com',
    'your-16-char-app-password',
    'your-16-character-app-password',
}


def _read_dotenv_values(filepath=None):
    """Parse a .env file into a dict without clobbering process environment variables."""
    if filepath is None:
        filepath = _DEFAULT_ENV_PATH
    if not os.path.exists(filepath):
        return {}

    try:
        from dotenv import dotenv_values
        raw = dotenv_values(filepath)
        return {k: (v or '').strip() for k, v in raw.items() if k}
    except ImportError:
        pass

    values = {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k:
                    values[k] = v
    except Exception as e:
        logger.warning(f"[.env] Error reading file: {e}")
    return values


def load_dotenv(filepath=None):
    """
    Populate os.environ from .env ONLY for variables that are not already set
    to a non-empty value in the process/OS environment.
    Blank entries in .env never overwrite real environment variables.
    """
    if filepath is None:
        filepath = _DEFAULT_ENV_PATH
    if not os.path.exists(filepath):
        return

    env_values = _read_dotenv_values(filepath)
    for k, v in env_values.items():
        if v and not os.environ.get(k, '').strip():
            os.environ[k] = v


# Load .env at import time (without overwriting OS/process environment variables)
load_dotenv()


def _get_setting(keys, dotenv_vals, default=''):
    """
    Resolve a configuration setting with clear precedence:
    1. Non-empty OS / process environment variable (os.environ)
    2. Non-empty Flask app.config (if inside an active Flask app context)
    3. Non-empty value from .env (supports hot-editing .env without restart)
    4. Default value
    """
    for key in keys:
        val = os.environ.get(key)
        if val is not None and str(val).strip():
            return str(val).strip()

    try:
        from flask import current_app
        for key in keys:
            val = current_app.config.get(key)
            if val is not None and str(val).strip():
                return str(val).strip()
    except RuntimeError:
        pass

    for key in keys:
        val = dotenv_vals.get(key)
        if val is not None and str(val).strip():
            return str(val).strip()

    return default


def _format_sender_header(raw_sender, username):
    """Ensure the From header is always a valid RFC 5322 email address."""
    display_default = 'Digital Marketplace for College Students'
    if raw_sender:
        if '<' in raw_sender and '>' in raw_sender and '@' in raw_sender:
            return raw_sender
        if '@' in raw_sender:
            return formataddr((display_default, raw_sender))
        if username:
            return formataddr((raw_sender, username))
        return raw_sender
    if username:
        return formataddr((display_default, username))
    return ''


def get_mail_config():
    """
    Read SMTP configuration from environment variables, Flask config, and .env.
    Does not require .env if credentials are already provided via environment variables.
    """
    dotenv_vals = _read_dotenv_values()

    server = _get_setting(
        ('MAIL_SERVER', 'SMTP_SERVER', 'SMTP_HOST', 'EMAIL_HOST'),
        dotenv_vals,
        'smtp.gmail.com',
    )
    port_raw = _get_setting(
        ('MAIL_PORT', 'SMTP_PORT', 'EMAIL_PORT'),
        dotenv_vals,
        '587',
    )
    try:
        port = int(port_raw)
    except (TypeError, ValueError):
        port = 587

    use_tls = _get_setting(
        ('MAIL_USE_TLS', 'SMTP_USE_TLS', 'EMAIL_USE_TLS'),
        dotenv_vals,
        'True',
    ).lower() in ('true', '1', 'yes')

    use_ssl = _get_setting(
        ('MAIL_USE_SSL', 'SMTP_USE_SSL', 'EMAIL_USE_SSL'),
        dotenv_vals,
        'False',
    ).lower() in ('true', '1', 'yes')

    username = _get_setting(
        (
            'MAIL_USERNAME', 'SMTP_USERNAME', 'SMTP_USER',
            'EMAIL_HOST_USER', 'EMAIL_USER', 'GMAIL_USER', 'GMAIL_USERNAME', 'SENDER_EMAIL',
        ),
        dotenv_vals,
        '',
    )
    password = _get_setting(
        (
            'MAIL_PASSWORD', 'SMTP_PASSWORD', 'SMTP_PASS',
            'EMAIL_HOST_PASSWORD', 'EMAIL_PASSWORD', 'GMAIL_APP_PASSWORD', 'GMAIL_PASSWORD',
        ),
        dotenv_vals,
        '',
    )
    # Gmail 16-char App Passwords are often copied with spaces ("abcd efgh ijkl mnop")
    if 'gmail' in server.lower() and ' ' in password and len(password.replace(' ', '')) == 16:
        password = password.replace(' ', '')

    raw_sender = _get_setting(
        ('MAIL_DEFAULT_SENDER', 'SMTP_SENDER', 'DEFAULT_FROM_EMAIL', 'MAIL_FROM'),
        dotenv_vals,
        '',
    )
    test_mode = _get_setting(
        ('OTP_TEST_MODE', 'OTP_MOCK_DELIVERY'),
        dotenv_vals,
        'False',
    ).lower() in ('true', '1', 'yes')

    return {
        'server': server,
        'port': port,
        'use_tls': use_tls,
        'use_ssl': use_ssl,
        'username': username,
        'password': password,
        'test_mode': test_mode,
        'sender': _format_sender_header(raw_sender, username),
    }


def _validate_smtp_credentials(config):
    """Return an error string if credentials are missing or left as template placeholders."""
    username = config['username']
    password = config['password']

    if not username or not password:
        return (
            "SMTP Configuration Missing: Sender email credentials (MAIL_USERNAME and MAIL_PASSWORD) "
            "are not set in environment variables or .env. Please configure your Gmail address and "
            "16-character Google App Password."
        )

    if username.lower() in _PLACEHOLDER_VALUES or password.lower() in _PLACEHOLDER_VALUES:
        return (
            "SMTP Configuration Incomplete: Placeholder values are still set for MAIL_USERNAME or "
            "MAIL_PASSWORD. Replace them with your real Gmail address and 16-character App Password."
        )

    return None


def _is_valid_email(email):
    return bool(email and re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email.strip()))


def _open_smtp_connection(config, timeout=15):
    """Open an SMTP/SMTP_SSL connection and upgrade via STARTTLS if configured."""
    context = ssl.create_default_context()
    if config['use_ssl']:
        server = smtplib.SMTP_SSL(config['server'], config['port'], context=context, timeout=timeout)
        server.ehlo()
        return server

    server = smtplib.SMTP(config['server'], config['port'], timeout=timeout)
    server.ehlo()
    if config['use_tls']:
        server.starttls(context=context)
        server.ehlo()
    return server


def _login_smtp(server, config):
    """Authenticate on an open SMTP connection without triggering multi-method disconnects."""
    if isinstance(server, smtplib.SMTP):
        auth_features = server.esmtp_features.get('auth', '')
        if 'PLAIN' in auth_features.split():
            # Prevent smtplib.login() from retrying AUTH LOGIN after a 535 on PLAIN,
            # which causes Gmail to close the socket and mask BadCredentials as a disconnect.
            server.esmtp_features['auth'] = 'PLAIN'
    server.login(config['username'], config['password'])


def _mask(email):
    """Return safely masked email for logging."""
    if '@' not in email:
        return 'invalid_email'
    local, domain = email.split('@', 1)
    return local[:3] + '***@' + domain


def render_otp_email_content(student_name, otp, purpose="signup"):
    """
    Returns (plain_text, html_text) for the OTP verification email.
    OTP is embedded in email content — never logged externally.
    """
    if purpose == "login":
        intro = "Use this 6-digit code to complete your sign-in:"
        heading = f"Your sign-in code, {student_name}"
        action = "sign in"
        email_title = "Your Sign-In OTP"
        html_intro = "Use this code to complete your sign-in:"
    elif purpose == "reset":
        intro = "Use this 6-digit verification code to reset your CollegeMarket password:"
        heading = f"Password Reset Request, {student_name}"
        action = "reset your password"
        email_title = "Password Reset OTP"
        html_intro = "We received a password reset request for your account. Enter the 6-digit code below to set a new password:"
    elif purpose == "password_change":
        intro = "Use this 6-digit verification code to confirm changing your CollegeMarket password:"
        heading = f"Password Change Verification, {student_name}"
        action = "verify your password change request"
        email_title = "Password Change OTP"
        html_intro = "We received a request to change your account password from Profile Settings. Enter the 6-digit OTP below to continue:"
    else:
        intro = "Thank you for registering. Please use the 6-digit verification code below to\ncomplete your email verification:"
        heading = f"Welcome to CollegeMarket, {student_name}!"
        action = "complete your student account verification"
        email_title = "Your Registration OTP"
        html_intro = "Thank you for joining our campus community. Enter the 6-digit OTP below to complete your student account verification:"

    plain_text = f"""Welcome to Digital Marketplace for College Students!

Hello {student_name},

{intro}

========================================
  YOUR VERIFICATION CODE: {otp}
========================================

• Expiration Time: This OTP is valid for 5 minutes only.
• Security Warning: Do not share your OTP with anyone. Our team will NEVER ask for it.

If you did not request this code, simply ignore this email.

Best regards,
The CollegeMarket Team
Digital Marketplace for College Students
"""

    html_text = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{email_title}</title>
</head>
<body style="margin:0;padding:0;background-color:#f1f5f9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#1e293b;">
  <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="background-color:#f1f5f9;padding:30px 15px;">
    <tr>
      <td align="center">
        <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%"
               style="max-width:580px;background-color:#ffffff;border-radius:16px;overflow:hidden;
                      box-shadow:0 10px 25px rgba(0,0,0,0.06);border:1px solid #e2e8f0;">

          <!-- Header -->
          <tr>
            <td style="background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 100%);padding:36px 30px;text-align:center;">
              <h1 style="margin:0;font-size:24px;font-weight:800;color:#ffffff;letter-spacing:-0.5px;">
                🎓 Digital Marketplace for College Students
              </h1>
              <p style="margin:8px 0 0 0;color:#e0e7ff;font-size:14px;">Campus Peer-to-Peer Academic Exchange</p>
            </td>
          </tr>

          <!-- Body -->
          <tr>
            <td style="padding:35px 35px 25px 35px;">
              <h2 style="margin:0 0 12px 0;font-size:20px;font-weight:700;color:#0f172a;">
                {heading}
              </h2>
              <p style="margin:0 0 24px 0;font-size:15px;line-height:1.6;color:#475569;">
                {html_intro}
              </p>

              <!-- OTP Box -->
              <table role="presentation" border="0" cellpadding="0" cellspacing="0" width="100%" style="margin:25px 0;">
                <tr>
                  <td align="center" style="background-color:#f8fafc;border:2px dashed #6366f1;border-radius:12px;padding:24px 15px;">
                    <div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:1.5px;color:#4f46e5;margin-bottom:8px;">
                      Verification Code
                    </div>
                    <div style="font-family:'Courier New',Courier,monospace;font-size:38px;font-weight:800;
                                letter-spacing:10px;color:#1e1b4b;margin:5px 0;">
                      {otp}
                    </div>
                    <div style="font-size:13px;font-weight:600;color:#dc2626;margin-top:8px;">
                      ⏱️ Valid for 5 minutes only
                    </div>
                  </td>
                </tr>
              </table>

              <!-- Security Warning -->
              <div style="background-color:#fffbeb;border-left:4px solid #f59e0b;padding:14px 18px;border-radius:6px;margin:25px 0;">
                <p style="margin:0;font-size:13px;line-height:1.5;color:#92400e;font-weight:600;">
                  ⚠️ <strong>Security Warning:</strong> Do not share your OTP with anyone.
                  CollegeMarket administrators will never ask for your OTP.
                </p>
              </div>

              <p style="margin:0 0 10px 0;font-size:13px;line-height:1.5;color:#64748b;">
                If you did not request this code, simply ignore this email. You must enter it to {action}.
              </p>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background-color:#f8fafc;border-top:1px solid #e2e8f0;padding:20px 30px;text-align:center;">
              <p style="margin:0 0 6px 0;font-size:13px;font-weight:600;color:#475569;">
                Digital Marketplace for College Students
              </p>
              <p style="margin:0;font-size:11px;color:#94a3b8;">
                Safe, verified peer-to-peer commerce for textbooks, calculators, and study materials.
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
    return plain_text, html_text


def send_otp_email(recipient_email, otp, student_name="Student", purpose="signup"):
    """
    Send a 6-digit OTP verification email to the student.

    Returns:
        (True, None)         — email delivered successfully
        (False, error_msg)   — delivery failed; error_msg is safe to show the user
    """
    config = get_mail_config()
    recipient_email = (recipient_email or '').strip()
    masked = _mask(recipient_email)

    if not _is_valid_email(recipient_email):
        return False, "Please enter a valid email address."

    # ── Test / mock mode (automated tests — never exposes OTPs or emails in logs) ──
    if config['test_mode']:
        logger.info(f"[TEST MODE] Mock OTP delivery for {masked}. OTP NOT actually sent.")
        return True, None

    # ── Credential check ───────────────────────────────────────────────────────
    cred_err = _validate_smtp_credentials(config)
    if cred_err:
        logger.error(f"[SMTP CONFIG] Cannot send to {masked}: credentials missing or placeholder.")
        return False, cred_err

    # ── Build email ────────────────────────────────────────────────────────────
    plain_body, html_body = render_otp_email_content(student_name, otp, purpose)
    msg = MIMEMultipart('alternative')
    subject_label = {
        'login': 'sign-in',
        'reset': 'password reset',
        'password_change': 'password change',
    }.get(purpose, 'verification')
    msg['Subject'] = f"{otp} is your {subject_label} code — Digital Marketplace"
    msg['From']    = config['sender']
    msg['To']      = recipient_email
    msg.attach(MIMEText(plain_body, 'plain', 'utf-8'))
    msg.attach(MIMEText(html_body,  'html',  'utf-8'))

    stage = "connection setup"
    try:
        logger.info(f"[SMTP] Connecting to {config['server']}:{config['port']} for {masked}…")
        with _open_smtp_connection(config, timeout=15) as server:
            stage = "authentication"
            _login_smtp(server, config)
            stage = "message delivery"
            refused = server.sendmail(config['username'], [recipient_email], msg.as_string())
            if refused:
                logger.error(f"[SMTP REFUSED] Server refused recipient {masked}: {refused}")
                return False, f"The recipient address '{recipient_email}' was rejected by the mail server."

        logger.info(f"[SMTP SUCCESS] OTP email delivered to {masked}.")
        return True, None

    except smtplib.SMTPAuthenticationError:
        err = (
            "Gmail SMTP Authentication Failed. "
            "Make sure: (1) 2-Step Verification is enabled on your Google Account, "
            "(2) MAIL_PASSWORD is a 16-character App Password (no spaces), not your regular Gmail password."
        )
        logger.error(f"[SMTP AUTH ERROR] Authentication failed for sender {_mask(config['username'])}.")
        return False, err

    except (smtplib.SMTPConnectError, ConnectionRefusedError, socket.timeout, socket.gaierror) as e:
        err = (
            f"Could not connect to SMTP server ({config['server']}:{config['port']}). "
            "Check your internet connection and firewall settings."
        )
        logger.error(f"[SMTP NETWORK ERROR] {err} Detail: {e}")
        return False, err

    except smtplib.SMTPServerDisconnected as e:
        err = (
            f"SMTP server disconnected during {stage}. Check Gmail SMTP access and account security, "
            "then retry. See the application log for the server detail."
        )
        logger.error(f"[SMTP DISCONNECTED] During {stage} for {masked}: {e}")
        return False, err

    except smtplib.SMTPRecipientsRefused:
        err = f"The recipient address '{recipient_email}' was rejected by the mail server."
        logger.error(f"[SMTP RECIPIENT ERROR] Recipient refused: {masked}")
        return False, err

    except smtplib.SMTPSenderRefused:
        err = "The sender address was rejected. Ensure MAIL_USERNAME is a valid Gmail address."
        logger.error(f"[SMTP SENDER ERROR] Sender refused: {_mask(config['username'])}")
        return False, err

    except smtplib.SMTPException as e:
        err = f"SMTP error while sending email: {type(e).__name__}"
        logger.error(f"[SMTP ERROR] {err} — {e}")
        return False, err

    except Exception as e:
        err = f"Unexpected error sending email: {type(e).__name__}"
        logger.error(f"[SMTP UNEXPECTED] {err} — {e}")
        return False, err


def diagnose_smtp(test_recipient):
    """
    Run a 6-stage SMTP diagnostic and return a results dict.
    Safe to call from an admin/debug route — never logs passwords.
    """
    config = get_mail_config()
    test_recipient = (test_recipient or '').strip()
    results = {
        'config_present':  False,
        'dns_resolved':    False,
        'tcp_connected':   False,
        'tls_established': False,
        'auth_successful': False,
        'mail_sent':       False,
        'details':         [],
        'error':           None,
    }

    masked_user = _mask(config['username']) if config['username'] else '(not set)'

    # Stage 1 — Credentials present?
    cred_err = _validate_smtp_credentials(config)
    if cred_err:
        results['details'].append(
            f"❌ Stage 1: Sender SMTP credentials missing or placeholder in environment / .env "
            f"(username: {masked_user}, password configured: {bool(config['password'])})"
        )
        results['error'] = cred_err
        return results
    results['config_present'] = True
    results['details'].append(f"✅ Stage 1: Credentials found (sender: {masked_user}, password: [set])")

    # Stage 2 — DNS
    try:
        ip = socket.gethostbyname(config['server'])
        results['dns_resolved'] = True
        results['details'].append(f"✅ Stage 2: DNS resolved '{config['server']}' → {ip}")
    except Exception as e:
        results['error'] = f"DNS resolution failed for '{config['server']}': {e}"
        results['details'].append(f"❌ Stage 2: {results['error']}")
        return results

    # Stages 3-6 — TCP / TLS / Auth / Send
    try:
        with _open_smtp_connection(config, timeout=12) as s:
            results['tcp_connected'] = True
            results['details'].append(f"✅ Stage 3: TCP connected to {config['server']}:{config['port']}")

            if config['use_ssl'] or config['use_tls']:
                results['tls_established'] = True
                mode = "SSL" if config['use_ssl'] else "STARTTLS"
                results['details'].append(f"✅ Stage 4: {mode} encryption negotiated successfully")

            _login_smtp(s, config)
            results['auth_successful'] = True
            results['details'].append(f"✅ Stage 5: Authenticated as {masked_user}")

            # Send a real test email
            plain, html = render_otp_email_content("Test Recipient", "123456")
            msg = MIMEMultipart('alternative')
            msg['Subject'] = "SMTP Diagnostic Test — Digital Marketplace"
            msg['From']    = config['sender']
            msg['To']      = test_recipient
            msg.attach(MIMEText(plain, 'plain', 'utf-8'))
            msg.attach(MIMEText(html,  'html',  'utf-8'))
            refused = s.sendmail(config['username'], [test_recipient], msg.as_string())
            if refused:
                raise smtplib.SMTPRecipientsRefused(refused)
            results['mail_sent'] = True
            results['details'].append(f"✅ Stage 6: Diagnostic email sent to {test_recipient}")

    except smtplib.SMTPAuthenticationError as e:
        results['error'] = f"Authentication failed: {e.smtp_error.decode() if isinstance(e.smtp_error, bytes) else str(e)}"
        results['details'].append(f"❌ Stage 5 Auth Error: {results['error']}")
    except Exception as e:
        results['error'] = str(e)
        results['details'].append(f"❌ SMTP Error: {results['error']}")

    return results
