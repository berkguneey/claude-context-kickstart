# Stack pack: frontend-web

Web applications (SPA, SSR or hybrid) built with React, Next.js, Vue, Nuxt,
Angular, SvelteKit or Astro talking to a backend API. Everything below is a
prompt for the interview or a checklist, not a statement about the user's
project. Defaults marked "recommend" are starting points the user can overrule;
always give the reason from the project's own answers.

Framework APIs and build-tool settings change between releases; read versions
from `package.json` or ask before writing version-specific details.

## Detect

Brownfield signals (any two suggest this pack when `fullstack-mvp` BaaS/free-tier
signals are absent):
- A web UI framework in `package.json` (`react`, `next`, `vue`, `nuxt`,
  `@angular/core`, `svelte`, `@sveltejs/kit`, `astro`).
- A frontend bundler or test runner (`vite`, `webpack`, `rspack`, `vitest`,
  `playwright`, `cypress`, `@testing-library/*`).
- Route/page directories (`app/`, `pages/`, `src/routes/`, `src/components/`).
- No server database driver or broker client in the same package (or a dedicated
  `web/` / `frontend/` workspace).

Greenfield: matches when the user describes a web app, admin panel, dashboard,
SPA or SSR frontend calling an existing or separate backend API without asking
for a free-tier BaaS MVP.

## Discover

Ask in addition to the base questions:
- Who are the primary users and on which devices/viewports (desktop-heavy admin
  tool versus mobile-first public site)?
- Does the app need SEO/public indexing, or is it behind authentication?
- Which backend APIs does it talk to, and who owns their contracts?

## Constraints add-ons

Use these to propose constraints; ask only what the repository and research
cannot answer, at most three per round:

1. **Browser and device support**: minimum supported browsers and mobile
   viewports.
2. **Accessibility (a11y)**: required WCAG level (for example WCAG 2.1 AA) and
   keyboard/screen-reader expectations.
3. **Internationalisation (i18n)**: languages, locales, currency/date formats,
   RTL support.
4. **Performance budgets**: target Core Web Vitals (LCP, INP, CLS) or bundle
   size limits (ask for numbers; do not invent).
5. **Security and hosting**: CDN/edge hosting, CSP requirements, cookie/domain
   topology with the backend API.

## Questions

Architecture decision points, in order. Each becomes a `(default)` in the
proposal; ask at most the three with the highest cost of reversal.

1. **Rendering strategy**: CSR/SPA, SSR, SSG/ISR, or hybrid per route. Recommend
   SSR/SSG for public SEO-sensitive pages and CSR/hybrid for authenticated
   dashboards; justify from Discover.
2. **API contract and client generation**: OpenAPI/GraphQL/tRPC typed client
   generation versus hand-written fetchers. Recommend typed contracts generated
   from the backend spec so schema drift breaks at compile time.
3. **Server state versus UI state**: keep API data in a server-state cache
   (query/mutation caching, invalidation, optimistic updates) and reserve client
   stores for pure UI state. Avoid duplicating server entities in global stores.
4. **Authentication and session security**: prefer `HttpOnly`, `Secure`,
   `SameSite` cookies via a BFF or same-site backend over storing access tokens
   in `localStorage` (XSS exposure). Define refresh and 401 redirect behaviour.
5. **Routing and code splitting**: route-based lazy loading, error boundaries,
   not-found/forbidden views, and URL-driven state for filters and pagination.
6. **Design system and styling**: component library, design tokens, theming,
   and form validation (schema-based, mirrored with server validation).
7. **Security headers and XSS/CSRF hygiene**: Content Security Policy (CSP),
   no unsanitised HTML injection, CSRF protection for cookie-authenticated
   mutations, public env-var prefix discipline (never put secrets in `VITE_*` /
   `NEXT_PUBLIC_*`).
8. **Performance and network hygiene**: avoid request waterfalls, paginate or
   virtualise large lists, optimise images and fonts, measure bundle size in CI.
9. **Accessibility baseline**: semantic HTML, labelled controls, visible focus
   rings, keyboard navigation, colour contrast, accessible error announcements.
10. **Observability**: client error tracking (with source maps), Real User
    Monitoring (Core Web Vitals), correlation IDs sent on API requests.
11. **Testing approach**: fast unit tests for pure logic, component tests for
    user interactions and states (loading, empty, error), and end-to-end tests
    for critical journeys.

## ADR seeds

Offer these as ADR candidates once the user has settled them:

- Rendering strategy (CSR, SSR, hybrid) and framework choice.
- API contract and typed client strategy.
- Server-state caching versus client-state management.
- Authentication session storage and token refresh flow.
- Design system, styling and form validation approach.
- Security headers (CSP) and public-vs-secret configuration rules.

## Architecture sections

Add to ARCHITECTURE.md:

- **Rendering and routes**: route groups, rendering mode per group, auth gate.
- **Backend contracts**: API base URLs, contract source (OpenAPI/GraphQL),
  error mapping and retry rules.
- **Security and public config**: session storage, CSP/CORS, list of public
  env-var names (no values).
- **Performance and a11y baseline**: budgets, caching, accessibility target.

## Spec prompts

Edge cases to walk through for features in this stack:

- Loading, empty, partial-data and error states for every view.
- Session expires mid-form or mid-navigation (preserve draft or redirect cleanly).
- Double click / double submit on mutating forms and buttons.
- Slow network or offline transition while submitting or paginating.
- Stale data when another user or tab updates the same resource.
- Deep link or browser refresh on a filtered/paginated/modal view.
- Keyboard-only navigation, focus management on modals, screen-reader errors.
- Narrow mobile viewport, long text/translations, and malformed backend errors.

## Verify

What tests and checks need in this stack:

- Type check and linter (including accessibility lint rules where available).
- Component tests asserting loading, empty, error and success states against
  mocked API responses (matching the backend contract).
- End-to-end tests (Playwright/Cypress) covering the critical user journey.
- Production build check (and bundle/Lighthouse check if configured).

Ask what the project already uses for each; do not choose tools.

## Drift signals

Beyond the generic signals:

- New or changed routes/pages or rendering modes (`ssr`, `use client`, loaders).
- New API endpoints called by the frontend that do not match the documented
  backend contract.
- New public environment variables (`NEXT_PUBLIC_*`, `VITE_*`, `PUBLIC_*`):
  verify none holds a secret.
- Changed authentication/session storage or CSP/security headers.
- Added UI component libraries or global state libraries.

## CLAUDE.md conventions

Ask which of these hold, and record only the confirmed ones:

- Commands to dev, type-check, lint, run unit/component tests, run a single
  test, run E2E tests and build.
- Where API clients/types live and how to regenerate them from OpenAPI/schemas.
- Rule: never store secrets in client code or public-prefixed env vars.
- Rule: every data view handles loading, empty and error states explicitly.
- Rule: every interactive control is keyboard-accessible with semantic HTML.
- Rule: keep server data in the query cache, not duplicated in global UI state.
