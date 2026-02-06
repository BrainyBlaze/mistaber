# Security Hardening & Email Notifications — Design Document

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add admin-gated user registration, reCAPTCHA, rate limiting, and SendGrid email notifications.

**Architecture:** Backend validates captcha and user status at the auth layer. Email service fires notifications asynchronously via SendGrid. Rate limiter protects all endpoints.

**Tech Stack:** SendGrid (email), Google reCAPTCHA v2 (bot prevention), slowapi (rate limiting), httpx (HTTP client for captcha verification)

---

## 1. User Status & Admin Approval

### User Model

Add `status` column to `users` table:

| Status | Meaning | Can login? |
|--------|---------|------------|
| `new` | Registered, awaiting admin review | No |
| `active` | Admin approved | Yes |
| `blocked` | Admin explicitly blocked | No |

Default: `new`. Admin activates via SQL: `UPDATE users SET status = 'active' WHERE username = 'xxx';`

### Registration Flow

1. Validate input + verify reCAPTCHA
2. Create user with `status='new'`
3. Send welcome email to user
4. Send notification email to admin
5. Return `RegisterResult(message="Thank you! An administrator will review your registration and contact you.")`
6. **No JWT token returned** — user cannot log in until activated

### Login Flow

1. Verify reCAPTCHA
2. Verify credentials
3. Check `user.status == 'active'` — if not, raise `AuthError("Your account is pending approval")`
4. Return token

### Alembic Migration

```python
op.add_column('users', sa.Column('status', sa.String(20), server_default='new', nullable=False))
```

---

## 2. reCAPTCHA v2

### Backend

New `app/services/recaptcha_service.py`:

```python
async def verify_recaptcha(token: str) -> bool:
    secret = os.environ.get("RECAPTCHA_SECRET_KEY")
    if not secret:
        return True  # Skip in local dev
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://www.google.com/recaptcha/api/siteverify",
            data={"secret": secret, "response": token},
        )
        return resp.json().get("success", False)
```

Called in both `register` and `login` resolvers before processing.

### Frontend

- Add `react-google-recaptcha` package
- Render widget on AuthPage below password field
- Pass token in `captchaToken` mutation variable
- Disable submit until captcha completed
- Site key from `VITE_RECAPTCHA_SITE_KEY` env var

---

## 3. Email Notifications (SendGrid)

New `app/services/email_service.py` with four notification functions:

| Trigger | Recipient | Subject |
|---------|-----------|---------|
| User registers | User email | Welcome to Mistaber |
| User registers | `ADMIN_EMAIL` | New user registration |
| Session created | `ADMIN_EMAIL` | New encoding session |
| Session finalized | `ADMIN_EMAIL` | Session finalized |

All fire-and-forget: log errors but never block the request. If `SENDGRID_API_KEY` is unset, skip silently (local dev).

### Integration Points

- `auth_service.register_user()` — welcome + admin notification after commit
- `session resolver create_session()` — admin notification
- Session finalization (phase advance to final) — admin notification

---

## 4. Rate Limiting

Add `slowapi` middleware to FastAPI:

| Endpoint | Limit |
|----------|-------|
| Login | 5/minute per IP |
| Register | 3/minute per IP |
| GraphQL (authenticated) | 60/minute per user |

### JWT Secret Validation

On startup, if `DATABASE_URL` contains `postgresql` (production mode):
- Refuse to start if `JWT_SECRET_KEY` is `changeme` or shorter than 32 characters

### Password Strength

Increase minimum to 8 characters, require at least one letter and one digit.

---

## 5. Environment Variables

New variables added to `.env.example`:

```bash
# SendGrid email
SENDGRID_API_KEY=
SENDGRID_SENDER=noreply@mistaber.ai
ADMIN_EMAIL=admin@mistaber.ai

# Google reCAPTCHA v2
RECAPTCHA_SECRET_KEY=
VITE_RECAPTCHA_SITE_KEY=
```

Docker Compose passes all backend vars at runtime. `VITE_RECAPTCHA_SITE_KEY` is a build arg for the frontend Dockerfile.

---

## 6. File Changes

**New files (3):**
- `dashboard/backend/app/services/email_service.py`
- `dashboard/backend/app/services/recaptcha_service.py`
- `dashboard/backend/app/db/migrations/versions/xxx_add_user_status.py`

**Modified backend (6):**
- `app/db/models.py` — Add `status` to User
- `app/services/auth_service.py` — Status check, no token on register, captcha, emails
- `app/graphql/resolvers/auth.py` — Return `RegisterResult` for register
- `app/graphql/types/auth.py` — Add `RegisterResult`, `status` to User
- `app/graphql/schema.py` — `captchaToken` param, rate limiting
- `app/main.py` — slowapi middleware, JWT validation
- `requirements.txt` — sendgrid, slowapi, httpx

**Modified frontend (2):**
- `src/pages/AuthPage.tsx` — reCAPTCHA widget, success screen, captchaToken
- `package.json` — react-google-recaptcha

**Config (2):**
- `.env.example` — New variables
- `docker-compose.yml` — Pass new env vars, frontend build arg
