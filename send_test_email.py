import sys
import os
from email_service import diagnose_smtp, get_mail_config

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else '240130510018.cs@gujaratvidyapith.org'
    print("=" * 65)
    print(" Digital Marketplace for College Students - SMTP Live Diagnostics")
    print("=" * 65)
    print(f"Target Email: {target}\n")

    diag = diagnose_smtp(target)

    for detail in diag['details']:
        print(f"  {detail}")

    print("\n" + "=" * 65)
    if diag['mail_sent']:
        print("🎉 SUCCESS: Real email dispatched and accepted by SMTP server!")
        print(f"Check the inbox (and spam folder) for {target}.")
    else:
        print("❌ FAILED: Email could not be delivered.")
        print(f"Reason: {diag['error']}")
        print("\nAction Required:")
        print("1. Open d:\\Digital_Marketplace\\.env")
        print("2. Set MAIL_USERNAME=your-actual-email@gmail.com")
        print("3. Set MAIL_PASSWORD=your-16-char-app-password")
        print("4. Re-run: python send_test_email.py <email>")
    print("=" * 65)

if __name__ == '__main__':
    main()
