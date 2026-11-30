# Redeemed Hacker Pro

Redeemed Hacker Pro is an online cybersecurity and digital-safety agency. The public website is a static HTML, CSS, and JavaScript site published with GitHub Pages.

## Website

- Production domain: https://redeemedhackerpro.com
- Main entry point: `index.html`
- Service pages: `services/` (including the 90-minute small-business cybersecurity awareness workshop)
- Learning content: `posts/` and `content/`
- Initial enquiry route: Google Forms, linked from the homepage
- Direct support: support@redeemedhackerpro.com
- Customer portal: `portal.html` (currently in maintenance mode)

## Deployment and publishing

GitHub Pages publishes the `main` branch from the repository root. The `CNAME` file configures the custom domain. Do not change the Pages source, domain, or DNS records without a separate deployment review.

The scheduled short-post workflow runs twice weekly and creates a content-review pull request; it does not push generated articles directly to `main`. It skips generation when a content-review PR is already open. Subject-level duplicate checks use normalized topics, curated topic groups, article headings, and conservative near-duplicate matching; tests run in CI. The workflow uses pinned action commit SHAs and least-privilege job permissions. Generated security advice must be checked for factual accuracy, relevance, and brand fit before merging. See `docs/GLOBAL-GROWTH-AND-CLIENT-ACQUISITION.md` for the international go-to-market plan, `docs/SMALL-TEAM-CYBERSECURITY-AWARENESS-WORKSHOP.md` for the facilitator guide, `docs/CLIENT-PROPOSAL-AND-DELIVERY-TEMPLATE.md` for the proposal format, and `docs/CLIENT-ONBOARDING-AND-QUALITY-CHECKLIST.md` for delivery controls. It must not promise cryptocurrency recovery or guaranteed protection.

## Customer portal status

**The public customer portal is intentionally paused.** The live `portal.html` page displays a maintenance notice and does not load the sign-in or registration interface. Do not enable account creation or accept case data until the actual Supabase project has been inspected and the database controls have passed the test plan.

The proposed customer-case schema and RLS migration is stored in `supabase/migrations/20261018000100_customer_cases.sql`. It is source code only; merging it into GitHub does not execute it against Supabase. Before opening the portal, inspect the actual database and confirm whether any existing tables, policies, users, or data need to be preserved.

The browser configuration in `supabase-config.js` contains a Supabase URL and public publishable key. A publishable key is designed for public browser use; it is not a service-role secret. Never place a service-role key, database password, or other privileged credential in this repository. Database access must be controlled by tested Row Level Security (RLS) policies.

## Local preview

Open `index.html` in a browser for a basic static preview. The current portal maintenance page is also static. The previous portal feature code is not proof of a working backend or secure production database.

## Security and privacy

- Never request passwords, one-time codes, wallet seed phrases, private keys, or remote-access credentials from customers.
- Only perform security testing with explicit authorization and a written scope.
- Keep legal pages accurate to actual data flows, operator identity, retention rules, providers, and applicable jurisdictions.
- See `SECURITY.md`, `docs/PRODUCTION-READINESS.md`, and `docs/customer-case-portal-setup.md` before a production release.
