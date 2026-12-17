
import os
import hmac
import hashlib
import secrets

from datetime import datetime, timedelta
from dotenv import load_dotenv

from database import db
from services.email_service import email_service


load_dotenv()


class OTPService:

    OTP_EXPIRY_MINUTES = 5
    MAX_ATTEMPTS = 5
    RESEND_COOLDOWN_SECONDS = 60
    MAX_SENDS = 3
    SEND_WINDOW_MINUTES = 15

    def __init__(self):
        self.secret = os.getenv("OTP_SECRET")

        if not self.secret:
            raise ValueError("OTP_SECRET is missing from .env")

    # -----------------------------
    # Generate OTP Hash
    # -----------------------------

    def hash_otp(self, otp):

        return hmac.new(
            self.secret.encode("utf-8"),
            otp.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    # -----------------------------
    # Send OTP
    # -----------------------------

    def send_otp(self, user_id, email):

        now = datetime.now()

        cutoff = (
            now - timedelta(minutes=self.SEND_WINDOW_MINUTES)
        ).strftime("%Y-%m-%d %H:%M:%S")

        # Check OTP send limit
        send_count = db.fetchone(
            """
            SELECT COUNT(*)
            FROM login_otp_challenges
            WHERE user_id = ?
            AND datetime(created_at) >= datetime(?)
            """,
            (user_id, cutoff)
        )[0]

        if send_count >= self.MAX_SENDS:
            return False, "OTP send limit reached. Try again later."

        # Check resend cooldown
        latest = db.fetchone(
            """
            SELECT last_sent_at
            FROM login_otp_challenges
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,)
        )

        if latest and latest[0]:

            last_sent = datetime.fromisoformat(latest[0])

            elapsed = (now - last_sent).total_seconds()

            if elapsed < self.RESEND_COOLDOWN_SECONDS:
                remaining = int(
                    self.RESEND_COOLDOWN_SECONDS - elapsed
                ) + 1

                return False, (
                    f"Please wait {remaining} seconds before resending."
                )

        # Generate secure 6-digit OTP
        otp = f"{secrets.randbelow(1000000):06d}"

        otp_hash = self.hash_otp(otp)

        expiry = (
            now + timedelta(minutes=self.OTP_EXPIRY_MINUTES)
        ).isoformat()

        # Invalidate previous unused OTPs
        db.execute(
            """
            UPDATE login_otp_challenges
            SET consumed_at = ?
            WHERE user_id = ?
            AND consumed_at IS NULL
            """,
            (now.isoformat(), user_id)
        )

        # Store new OTP challenge
        db.execute(
            """
            INSERT INTO login_otp_challenges
            (
                user_id,
                otp_hash,
                expires_at,
                attempts,
                last_sent_at
            )
            VALUES (?, ?, ?, 0, ?)
            """,
            (
                user_id,
                otp_hash,
                expiry,
                now.isoformat()
            )
        )

        challenge = db.fetchone(
            """
            SELECT id
            FROM login_otp_challenges
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,)
        )

        challenge_id = challenge[0]

        # Send email
        success, message = email_service.send_otp(
            email,
            otp
        )

        if not success:

            db.execute(
                """
                DELETE FROM login_otp_challenges
                SET consumed_at = ?
                WHERE id = ?
                """,
                (datetime.now().isoformat(), challenge_id)
            )

            return False, message

        return True, "OTP sent successfully to your registered email."

    # -----------------------------
    # Verify OTP
    # -----------------------------

    def verify_otp(self, user_id, entered_otp):

        challenge = db.fetchone(
            """
            SELECT
                id,
                otp_hash,
                expires_at,
                attempts
            FROM login_otp_challenges
            WHERE user_id = ?
            AND consumed_at IS NULL
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,)
        )

        if not challenge:
            return False, "No active OTP found. Please request a new OTP."

        challenge_id, stored_hash, expires_at, attempts = challenge

        # Check attempt limit
        if attempts >= self.MAX_ATTEMPTS:
            db.execute(
                """
                UPDATE login_otp_challenges
                SET consumed_at = ?
                WHERE id = ?
                """,
                (datetime.now().isoformat(), challenge_id)
            )

            return False, "Too many incorrect attempts. Request a new OTP."

        # Check expiry
        expiry_time = datetime.fromisoformat(expires_at)

        if datetime.now() > expiry_time:

            db.execute(
                """
                UPDATE login_otp_challenges
                SET consumed_at = ?
                WHERE id = ?
                """,
                (datetime.now().isoformat(), challenge_id)
            )

            return False, "OTP expired. Please request a new OTP."

        # Validate OTP format
        if not entered_otp.isdigit() or len(entered_otp) != 6:

            return self._failed_attempt(
                challenge_id,
                attempts
            )

        # Verify secure hash
        entered_hash = self.hash_otp(entered_otp)

        if not hmac.compare_digest(stored_hash, entered_hash):

            return self._failed_attempt(
                challenge_id,
                attempts
            )

        # Mark OTP as consumed
        db.execute(
            """
            UPDATE login_otp_challenges
            SET consumed_at = ?
            WHERE id = ?
            """,
            (datetime.now().isoformat(), challenge_id)
        )

        return True, "OTP verified successfully."

    # -----------------------------
    # Failed Attempt Handler
    # -----------------------------

    def _failed_attempt(self, challenge_id, attempts):

        attempts += 1

        db.execute(
            """
            UPDATE login_otp_challenges
            SET attempts = ?,
                consumed_at = CASE
                    WHEN ? >= ? THEN ?
                    ELSE consumed_at
                END
            WHERE id = ?
            """,
            (
                attempts,
                attempts,
                self.MAX_ATTEMPTS,
                datetime.now().isoformat(),
                challenge_id
            )
        )

        remaining = self.MAX_ATTEMPTS - attempts

        if remaining <= 0:
            return False, "Too many incorrect attempts. Request a new OTP."

        return False, (
            f"Incorrect OTP. Attempts remaining: {remaining}"
        )


otp_service = OTPService()
