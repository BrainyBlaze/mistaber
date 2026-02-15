# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| latest  | :white_check_mark: |

## Reporting a Vulnerability

If you discover a security vulnerability in Mistaber, please report it responsibly.

**Do NOT open a public GitHub issue for security vulnerabilities.**

### How to Report

Email **security@brainyblaze.com** with:

1. A description of the vulnerability
2. Steps to reproduce (if applicable)
3. Potential impact assessment
4. Any suggested fixes (optional)

### What to Expect

- **Acknowledgment** within 48 hours of your report
- **Assessment** within 7 business days
- **Fix timeline** communicated after assessment
- **Credit** in the release notes (unless you prefer anonymity)

### Scope

The following are in scope:

- Mistaber core engine (`mistaber/`)
- Dashboard backend API (`dashboard/backend/`)
- Dashboard frontend (`dashboard/frontend/`)
- Plugin tooling (`marketplace/plugins/`)
- CI/CD pipeline security (`.github/workflows/`)

The following are out of scope:

- Third-party dependencies (report to their maintainers directly)
- Issues in development-only tooling that cannot affect production
- Social engineering attacks

## Security Practices

- All API endpoints require JWT authentication
- GraphQL introspection is disabled in production
- File path traversal is prevented via `is_relative_to()` checks
- CORS is restricted to configured origins
- Secrets are managed via environment variables, never committed to source
