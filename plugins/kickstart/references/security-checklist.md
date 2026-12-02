# Application security checklist

Shared reference for `architecture`, `spec` (`.contract.md`) and `implement`.
Complements `secrets-safety.md` (which keeps credentials out of git) with
runtime security rules for APIs, web apps and mobile backends.

## 1. Authentication and authorization

- **Verify authorization on every read and write (prevent IDOR/BOLA)**: check
  that the authenticated principal owns or has permission for the target
  resource on the server. Never trust client-supplied `userId`, `tenantId`,
  `role`, `price` or `discount` fields.
- **Check auth before parsing untrusted bodies** where practical, so
  unauthenticated requests fail fast with `401` instead of leaking validation
  details.
- **Constant-time comparisons**: compare API keys, webhook signatures and HMAC
  digests in constant time (`hmac.compare_digest`, `crypto.timingSafeEqual`,
  `MessageDigest.isEqual`). Store only hashes (or strong password KDFs such as
  Argon2id/bcrypt) for secrets and passwords.

## 2. Input validation and injection prevention

- **Parameterized queries only**: never concatenate untrusted input into SQL,
  NoSQL queries, LDAP filters or shell commands.
- **Prevent mass assignment**: bind request payloads to explicit, allow-listed
  DTO/schema fields and reject unknown fields on sensitive endpoints.
- **Bound every input**: enforce type strictness, min/max lengths, array size
  limits and upload MIME/size limits at the boundary.
- **File paths and outbound URLs**: canonicalize paths and verify they stay
  under the intended root (prevent path traversal); validate outbound URLs
  against an allow-list and block private/metadata IP ranges (prevent SSRF).

## 3. Web, API and session hygiene

- **CSRF protection**: cookie-authenticated state-changing endpoints require
  explicit CSRF defense (token header, custom header or Fetch Metadata), not
  `SameSite` alone. Never mutate state on `GET`.
- **Safe error responses**: return stable, documented error codes (for example
  RFC 9457) and never leak stack traces, SQL statements, internal hostnames or
  secret values to clients.
- **Abuse controls**: apply rate limits on login, signup, password reset, code
  redemption and public endpoints; avoid account enumeration in auth errors.
- **Security headers and XSS**: avoid unsanitised HTML rendering, set
  appropriate CSP/CORS headers, and keep secrets out of client bundles.
