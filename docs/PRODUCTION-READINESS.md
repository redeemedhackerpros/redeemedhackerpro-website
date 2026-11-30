# Production readiness and security release checklist

This checklist distinguishes controls visible in the repository from controls that must be verified in the live provider accounts. A source file or frontend check is not proof that a production database is secure.

## Current production state (verified 30 November 2026)

- The public site is published through GitHub Pages from `main` and the repository root.
- The public homepage's initial enquiry flow links to Google Forms and retains a direct support email link. It discloses that the visitor leaves the site to submit the external form and warns against sharing secrets.
- The public customer portal is intentionally in maintenance mode. Sign-in and account creation are paused; the live page directs visitors to the enquiry form or support email.
- `supabase-config.js` contains a browser-facing Supabase URL and public publishable key. No privileged service-role credential is configured there. Never add a service-role key to a public repository.
- The portal source code contains an explicit customer `user_id` filter for normal customer case-list reads. This is defense in depth only; database RLS must enforce authorization for every API request.
- The proposed case schema and RLS migration is committed in `supabase/migrations/20261018000100_customer_cases.sql`. **It has not been applied to, or verified against, the live Supabase project.**
- The scheduled publishing workflow runs twice weekly (Tuesday and Friday at 09:17 UTC), generates a review pull request, and does not push content directly to `main`. It skips generation when a content-review PR is already open.
- The publishing workflow pins its GitHub Actions dependencies to specific commit SHAs and grants write permissions only to the job that creates the content PR.
- The active `Protect main branch` ruleset targets the default branch, requires pull requests, blocks force pushes, restricts branch deletion, and has no bypass actors. It currently requires zero approving reviews and has no required status checks. An independent review is still recommended.
- The legal page improvements remain in draft PR #22; the public legal pages have not yet been replaced with those drafts.

## Supabase: required before real case data

- [ ] Connect to and verify the actual Supabase project that matches `supabase-config.js`.
- [ ] Confirm the project owner, environment, region, billing, and authorized administrators.
- [ ] Inspect the existing database, tables, grants, RLS policies, functions, triggers, Auth settings, users, backups, and logs before applying any migration.
- [ ] Confirm whether any existing customer data or user accounts must be preserved.
- [ ] Review `supabase/migrations/20261018000100_customer_cases.sql` against the actual project before applying it.
- [ ] Confirm RLS is enabled on `customer_cases` and `staff_members`.
- [ ] Confirm there is no anonymous access to case records or staff membership and no client-facing grant to the staff-membership table.
- [ ] Test customer A can read only customer A's cases.
- [ ] Test customer B cannot read or update customer A's cases, including by manipulating IDs or API requests.
- [ ] Test customers cannot set case status or staff responses.
- [ ] Test staff membership cannot be self-assigned or read/modified by ordinary users.
- [ ] Test staff can read/update cases only when the database verifies staff membership and the JWT assurance level is `aal2`.
- [ ] Verify staff update grants are limited to `status` and `staff_response`.
- [ ] Enable email confirmation and password reset; configure exact production site and redirect URLs (no wildcard redirects).
- [ ] Configure abuse controls/rate limiting, backups, operational monitoring, and a documented deletion and incident-response process.
- [ ] Verify that no service-role key, database password, seed phrase, or other privileged secret is ever placed in browser code, repository files, or customer enquiry flows.
- [ ] Keep public registration paused until all above checks are complete.

The migration is proposed source code, not evidence of live database configuration. No database settings or data have been changed by the repository updates.

## GitHub and publishing

- [x] Require pull requests for changes to `main` (active `Protect main branch` ruleset).
- [ ] Require at least one independent review for production changes where staffing permits.
- [ ] Add automated validation checks and make appropriate checks required before merge.
- [x] Block force pushes and branch deletion on `main` (active ruleset; no bypass actors).
- [ ] Enable account 2FA for all repository collaborators.
- [ ] Review collaborator access and remove accounts that no longer need write access.
- [x] Use least-privilege workflow permissions and pinned action SHAs.
- [x] Keep scheduled article publishing behind a pull request; do not permit automated direct pushes to `main`.
- [ ] Review generated posts for factual accuracy, non-repetition, useful detail, and brand fit before merging.
- [ ] Review Dependabot action updates before merging major version changes.
- [ ] Verify the repository setting allowing GitHub Actions to create pull requests remains enabled, since the content workflow depends on it.

## Privacy and terms: information the business owner must complete

- [ ] Legal operator/entity name and trading name.
- [ ] Business/contact address and country.
- [ ] Applicable governing jurisdiction and complaint/dispute process.
- [ ] Effective date and review date.
- [ ] Google Forms questions, response access, account owner, and retention practices.
- [ ] Support mailbox provider, authorized mailbox users, MFA, forwarding, and retention practices.
- [ ] Supabase project region, data categories, subprocessors, backups, logs, deletion route, and international-transfer arrangements.
- [ ] Case/enquiry retention period, deletion criteria, and request process.
- [ ] Payment provider, cancellation, refund, and tax terms if payments are introduced.
- [ ] Cookie, analytics, and hosting-log practices.
- [ ] Legal review for the jurisdictions in which services are actively marketed and customers are accepted.

The legal page drafts in PR #22 must not be represented as finalized legal advice or a completed compliance programme until the facts and legal review items above are addressed.

## Release process

1. Complete the checklist items relevant to the feature.
2. Test changes on a preview environment with synthetic data only.
3. Review the pull request diff and relevant automated checks.
4. Merge only after the designated reviewer approves.
5. Confirm the GitHub Pages build and deployment succeed.
6. Verify public pages, links, forms, mobile layout, and accessibility.
7. Record the release commit and a rollback plan.
