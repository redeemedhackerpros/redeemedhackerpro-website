# Redeemed Hacker Pro

Redeemed Hacker Pro is an online cybersecurity and digital-safety agency. The public website is a static HTML, CSS, and JavaScript site published with GitHub Pages.

## Website

- Production domain: https://redeemedhackerpro.com
- Main entry point: `index.html`
- Service pages: `services/`
- Learning content: `posts/` and `content/`
- Public enquiry form: Google Forms link configured in `script.js`
- Customer portal interface: `portal.html`, `portal.css`, and `portal.js`

## Deployment

GitHub Pages currently publishes the `main` branch from the repository root. The `CNAME` file configures the custom domain. Do not change the Pages source, domain, or DNS records without a separate deployment review.

The scheduled content workflow creates a review pull request and does not push generated posts directly to `main`. If a content-review PR is already open, the workflow leaves it unchanged. Generated security advice must be checked for factual accuracy and must not promise recovery of cryptocurrency or guaranteed protection.

## Customer portal

The portal frontend uses Supabase Auth and a browser-safe publishable key from `supabase-config.js`. A publishable key is public by design; never place a Supabase service-role key, database password, or other privileged secret in this repository.

**Do not use the portal for real customer case data until the database migration and Row Level Security (RLS) policies have been applied and tested in the actual Supabase project.** The migration currently lives in a draft pull request and is not evidence that the production database is configured. Test with two separate customer accounts and a staff account before launch.

## Local preview

Open `index.html` in a browser for a basic static preview. The Supabase-backed portal requires the configured Supabase project and its authentication redirect settings; a local visual preview does not test database security.

## Security and privacy

- Never request passwords, one-time codes, wallet seed phrases, or private keys from customers.
- Only perform security testing with explicit authorization and a defined scope.
- Keep legal pages accurate to the actual data flows, service operator, retention rules, and applicable jurisdictions.
- See `SECURITY.md` and `docs/PRODUCTION-READINESS.md` before making a production release.
