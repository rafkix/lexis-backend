# app/modules/email_templates/templates.py


def _wrap(body: str) -> str:
    return f"""
    <div style="max-width:560px;margin:0 auto;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#fff;border-radius:12px;overflow:hidden;border:1px solid #e5e7eb;box-shadow:0 4px 24px rgba(0,0,0,0.06);">
      <div style="background:linear-gradient(135deg,#4f46e5 0%,#6366f1 100%);padding:2rem;text-align:center;">
        <img src="https://www.lexis.uz/images/lexis-logo.png" alt="Lexis" style="max-height:44px;" />
      </div>
      <div style="padding:2.5rem;">
        {body}
      </div>
      <div style="background:#f9fafb;padding:1.25rem 2.5rem;text-align:center;border-top:1px solid #e5e7eb;">
        <p style="font-size:12px;color:#9ca3af;margin:0 0 4px;">&copy; 2026 Lexis. All rights reserved.</p>
        <p style="font-size:12px;margin:0;">
          <a href="https://lexis.uz" style="color:#4f46e5;text-decoration:none;">lexis.uz</a>
          &nbsp;&middot;&nbsp;
          <a href="mailto:support@lexis.uz" style="color:#4f46e5;text-decoration:none;">support@lexis.uz</a>
        </p>
      </div>
    </div>
    """


def _button(text: str, href: str) -> str:
    return f"""
    <div style="text-align:center;margin:2rem 0;">
      <a href="{href}"
         style="display:inline-block;background:#4f46e5;color:#fff;text-decoration:none;
                padding:0.8rem 2.25rem;border-radius:8px;font-size:15px;font-weight:600;
                letter-spacing:0.01em;">
        {text}
      </a>
    </div>
    """


def _info_box(rows: list[tuple[str, str]]) -> str:
    rows_html = "".join(
        f"""
        <tr>
          <td style="color:#6b7280;padding:8px 0;font-size:14px;border-bottom:1px solid #e5e7eb;">{label}</td>
          <td style="color:#4f46e5;font-weight:600;text-align:right;font-size:14px;border-bottom:1px solid #e5e7eb;">{value}</td>
        </tr>
        """
        for label, value in rows
    )
    return f"""
    <div style="background:#f5f3ff;border-radius:8px;padding:1.25rem 1.5rem;margin:1.5rem 0;">
      <table style="width:100%;border-collapse:collapse;">
        {rows_html}
      </table>
    </div>
    """


def _link_box(link: str) -> str:
    return f"""
    <div style="background:#f9fafb;border-radius:8px;padding:1rem 1.25rem;margin:1.5rem 0;">
      <p style="font-size:12px;color:#9ca3af;margin:0 0 4px;">Or copy the link into your browser:</p>
      <p style="font-size:12px;color:#4f46e5;margin:0;word-break:break-all;">{link}</p>
    </div>
    """


def _footer_note(*lines: str) -> str:
    notes_html = "".join(
        f'<p style="font-size:12px;color:#9ca3af;margin:0 0 4px;">{line}</p>'
        for line in lines
    )
    return f"""
    <div style="border-top:1px solid #e5e7eb;padding-top:1.25rem;margin-top:1.75rem;">
      {notes_html}
    </div>
    """


# ─────────────────────────────────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────────────────────────────────


def get_otp_email_html(code: str, expire_minutes: int = 5) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello,</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Your verification code</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Use the one-time code below to verify your account. Do not share it with anyone.
        </p>
        <div style="background:#f5f3ff;border-radius:10px;padding:2rem;margin:1.5rem 0;text-align:center;">
          <p style="font-size:40px;font-weight:800;color:#4f46e5;margin:0;letter-spacing:10px;font-variant-numeric:tabular-nums;">{
        code
    }</p>
        </div>
        {
        _footer_note(
            f"This code expires in <strong>{expire_minutes} minutes</strong>.",
            "If you did not request this code, you can safely ignore this email.",
        )
    }
    """
    return _wrap(body)


def get_email_verification_html(verify_link: str) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello,</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Confirm your email address</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Thank you for signing up for Lexis. Click the button below to verify
          your email address and activate your account.
        </p>
        {_button("Confirm email address", verify_link)}
        {_link_box(verify_link)}
        {
        _footer_note(
            "This link is valid for <strong>24 hours</strong>.",
            "If you did not create a Lexis account, please ignore this email.",
        )
    }
    """
    return _wrap(body)


def get_reset_email_html(reset_link: str) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello,</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Reset your password</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          We received a request to reset the password for your Lexis account.
          Click the button below to choose a new password.
        </p>
        {_button("Reset password", reset_link)}
        {_link_box(reset_link)}
        {
        _footer_note(
            "This link is valid for <strong>30 minutes</strong>.",
            "If you did not request a password reset, you can safely ignore this email.",
        )
    }
    """
    return _wrap(body)


# ─────────────────────────────────────────────────────────────────────
# ACCOUNT
# ─────────────────────────────────────────────────────────────────────


def get_account_setup_email_html(
    setup_link: str,
    full_name: str,
    unique_id: str,
) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {
        full_name
    }!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Your Lexis account is ready</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          An account has been automatically created for you as part of your exam registration.
          Set a username and password to get started.
        </p>
        <div style="background:#f5f3ff;border-radius:8px;padding:1.5rem;margin:1.5rem 0;text-align:center;">
          <p style="font-size:13px;color:#6b7280;margin:0 0 0.5rem;text-transform:uppercase;letter-spacing:0.05em;">Your unique ID</p>
          <p style="font-size:26px;font-weight:800;color:#4f46e5;margin:0;letter-spacing:4px;">{
        unique_id
    }</p>
        </div>
        {_button("Set up my account", setup_link)}
        {_link_box(setup_link)}
        {
        _footer_note(
            "This link is valid for <strong>7 days</strong>.",
            "If you did not register for an exam, please ignore this email.",
        )
    }
    """
    return _wrap(body)


def account_deletion_html(full_name: str) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {
        full_name
    }!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Your account has been deleted</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Your Lexis account and all associated data have been permanently deleted.
          We're sorry to see you go.
        </p>
        <div style="background:#fef2f2;border-radius:8px;padding:1.25rem 1.5rem;margin:1.5rem 0;border-left:4px solid #ef4444;">
          <p style="font-size:14px;color:#6b7280;margin:0;">
            If you did not request this or believe this was a mistake,
            please contact us immediately at
            <a href="mailto:support@lexis.uz" style="color:#4f46e5;">support@lexis.uz</a>
          </p>
        </div>
        {
        _footer_note(
            "This action is permanent and cannot be undone.",
            "If you wish to use Lexis again, you will need to create a new account.",
        )
    }
    """
    return _wrap(body)


# ─────────────────────────────────────────────────────────────────────
# EXAM
# ─────────────────────────────────────────────────────────────────────


def exam_registration_html(
    full_name: str,
    exam_name: str,
    exam_date: str,
    exam_location: str,
    unique_id: str,
) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {
        full_name
    }!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Exam registration confirmed ✅</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          You have successfully registered for the exam. Here are your details:
        </p>
        {
        _info_box(
            [
                ("Exam", exam_name),
                ("Date", exam_date),
                ("Location", exam_location),
            ]
        )
    }
        <div style="background:#f5f3ff;border-radius:8px;padding:1.5rem;margin:1.5rem 0;text-align:center;">
          <p style="font-size:13px;color:#6b7280;margin:0 0 0.5rem;text-transform:uppercase;letter-spacing:0.05em;">Registration ID</p>
          <p style="font-size:26px;font-weight:800;color:#4f46e5;margin:0;letter-spacing:4px;">{
        unique_id
    }</p>
          <p style="font-size:12px;color:#9ca3af;margin:0.5rem 0 0;">Please keep this ID for exam day</p>
        </div>
        {_button("View my registrations", "https://lexis.uz")}
        {
        _footer_note(
            "If you have any questions, reply to this email or contact us at support@lexis.uz"
        )
    }
    """
    return _wrap(body)


# ─────────────────────────────────────────────────────────────────────
# BILLING
# ─────────────────────────────────────────────────────────────────────


def subscription_purchased_html(
    full_name: str,
    plan_name: str,
    end_date: str,
    auto_renew: bool,
) -> str:
    auto_renew_text = "Enabled" if auto_renew else "Disabled"
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {
        full_name
    }!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Subscription activated 🎉</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Your subscription has been successfully activated. Here is a summary:
        </p>
        {
        _info_box(
            [
                ("Plan", plan_name),
                ("Valid until", end_date),
                ("Auto-renewal", auto_renew_text),
            ]
        )
    }
        {_button("Go to Lexis", "https://lexis.uz")}
        {_footer_note("If you have any questions, contact us at support@lexis.uz")}
    """
    return _wrap(body)


def subscription_expired_html(full_name: str, plan_name: str) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {full_name}!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Your subscription has expired</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Your <strong style="color:#111827;">{plan_name}</strong> subscription has expired.
          Renew now to continue enjoying all Lexis features without interruption.
        </p>
        {_button("Renew subscription", "https://lexis.uz/pricing")}
        {_footer_note("If you have any questions, contact us at support@lexis.uz")}
    """
    return _wrap(body)


def subscription_warning_html(
    full_name: str,
    plan_name: str,
    days_left: int,
) -> str:
    days_text = "1 day" if days_left == 1 else f"{days_left} days"
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {full_name}!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">⚠️ Your subscription expires in {days_text}</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Your <strong style="color:#111827;">{plan_name}</strong> subscription will expire in
          <strong style="color:#111827;">{days_text}</strong>.
          Renew now to avoid losing access to all features.
        </p>
        {_button("Renew now", "https://lexis.uz/pricing")}
        {_footer_note("If you have any questions, contact us at support@lexis.uz")}
    """
    return _wrap(body)


def promo_code_html(
    full_name: str,
    code: str,
    discount_text: str,
) -> str:
    body = f"""
        <p style="color:#6b7280;margin:0 0 0.25rem;font-size:14px;">Hello, {
        full_name
    }!</p>
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 1rem;">Promo code applied 🎁</h2>
        <p style="font-size:14px;color:#6b7280;line-height:1.7;margin:0 0 1.5rem;">
          Your promo code has been successfully applied to your subscription.
        </p>
        {
        _info_box(
            [
                ("Promo code", code),
                ("Discount", discount_text),
            ]
        )
    }
        {_button("Go to Lexis", "https://lexis.uz")}
        {_footer_note("If you have any questions, contact us at support@lexis.uz")}
    """
    return _wrap(body)
