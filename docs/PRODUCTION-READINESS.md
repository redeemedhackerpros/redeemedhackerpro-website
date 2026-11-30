# Production readiness and security release checklist

This checklist records the controls that must be verified before opening the customer portal or changing the production publishing process.

## Confirmed from repository review

- The site is a GitHub Pages static site served from `main` and the repository root.
- The public Supabase browser config contains a URL and publishable key, not a service-role key.
- The portal frontend implements email/password authentication and TOTP MFA checks for staff.
- The portal customer-case list should filter ordinary users to their own user ID. Database RLS remains authoritative.
- The customer-case schema and RLS migration are in draft PR #2, not on `main`.
- The scheduled publishing workflow was changed in PR #6 to create a review pull request rather than push generated content directly to `main`; it skips a run while a content-review PR is already open.
- The active `Protect main branch` ruleset requires pull requests, blocks force pushes, restricts branch deletion, and has no bypass actors. It currently requires 0 approving reviews, so an independent review is recommended even though it is not technically required by the ruleset.

## Supabase: required before real case data

- [ ] Confirm the actual Supabase project owner and project environment.
- [ ] Confirm whether the migration `supabase/migrations/20261018000100_customer_cases.sql` has been applied. Do not infer this from its presence in GitHub.
- [ ] Review the migration against the actual database schema and Supabase grants.
- [ ] Confirm RLS is enabled on `customer_cases` and `staff_members`.
- [ ] Confirm there is no anonymous access to case records or staff membership.
- [ ] Test customer A can read only customer A's cases.
- [ ] Test customer B cannot read or update customer A's cases, including by manipulating IDs or API requests.
- [ ] Test customers cannot set case status or staff responses.
- [ ] Test staff membership cannot be self-assigned or read/modified by ordinary users.
- [ ] Test staff can read/update cases only after MFA reaches AAL2.
- [ ] Verify staff update grants are limited to `status` and `staff_response`.
- [ ] Configure email confirmation, password reset, exact production redirect URLs, abuse controls, backups, and alerting.
- [ ] Confirm a retention/deletion process and incident-response owner.

The repository migration is a proposed starting point, not proof of live database configuration. No database settings have been inspected or changed by this repository review.

## GitHub and publishing

- [x] Require pull requests for changes to `main` (active `Protect main branch` ruleset).
- [ ] Require at least one independent review for production changes where staffing permits.
- [ ] Require passing checks before merge.
- [x] Block force pushes and branch deletion on `main` (active ruleset; no bypass actors).
- [ ] Enable account 2FA for all repository collaborators.
- [ ] Review collaborator access and remove accounts that no longer need write access.
- [ ] Keep workflow permissions least-privilege and use Dependabot for GitHub Actions updates.
- [ ] Verify the scheduled publishing workflow creates a review PR and does not push directly to `main`.
- [ ] Review generated posts for factual accuracy before merging.

## Privacy and terms: information the business owner must complete

- [ ] Legal operator/entity name and trading name.
- [ ] Business/contact address and monitored privacy/security contact.
- [ ] Applicable governing jurisdiction and dispute/complaints process.
- [ ] Effective date and review date.
- [ ] Google Forms configuration, response access, and retention practices.
- [ ] Supabase project region, data categories, subprocessors, and international-transfer arrangements.
- [ ] Case/enquiry retention period, deletion criteria, and request process.
- [ ] Payment provider and refund/cancellation rules, if payments are introduced.
- [ ] Cookie, analytics, and server-log practices.
- [ ] Legal review for jurisdictions in which the agency actively offers services.

The repository's legal pages are draft templates. They should not be represented as completed legal advice or a finalized compliance programme.

## Release process

1. Complete the checklist items that apply to the feature.
2. Test changes on a preview environment with synthetic data only.
3. Review the pull request diff and CI results.
4. Merge only after the designated reviewer approves.
5. Confirm the GitHub Pages deployment and production pages.
6. Test enquiry/contact and accessibility flows.
7. Record the release commit and rollback plan.
