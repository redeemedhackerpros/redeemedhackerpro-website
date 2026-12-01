# RHP CRM and international client-acquisition operating guide

**Purpose:** turn legitimate business enquiries into well-qualified conversations and carefully scoped workshop engagements. This is an operating guide, not a promise of client volume or a legal compliance certification.

## 1. System architecture

- **Public website:** the existing `/work-with-us.html` page explains the international offer and links to the enquiry form and email. Keep this as the public front door.
- **Enquiry capture:** the existing Google Form and support mailbox receive enquiries. Keep the form provider as the collection point until an approved CRM connection is configured.
- **CRM:** use a private HubSpot workspace as the system of record for organisation/contact details, consent/source notes, deal stage and follow-up tasks.
- **Content and referrals:** the learning hub, free checklist and partner page attract relevant visitors. Use helpful, accurate material rather than mass-produced duplicate posts.
- **Automation:** automate reminders and draft preparation only after the CRM is connected and tested. Do not automatically send bulk unsolicited messages.

Do not place prospect names, personal email addresses, phone numbers, enquiry text, deal notes, API keys or other customer information in this public GitHub repository, GitHub issues, website JavaScript or static JSON files.

## 2. Recommended CRM pipeline

Create one deal pipeline named **RHP Business Training** with these stages:

1. **New enquiry** — form or email received; not yet reviewed.
2. **Qualification** — check organisation type, country/time zone, team size, stated need and whether the request matches the published service.
3. **Discovery scheduled** — a short conversation has been agreed.
4. **Proposal in preparation** — delivery requirements and commercial terms are being confirmed.
5. **Proposal sent** — written scope, fee, dates, payment terms and cancellation terms have been sent.
6. **Decision pending** — prospect is considering the proposal; next follow-up date is recorded.
7. **Won / onboarding** — written acceptance and agreed payment/onboarding conditions are satisfied.
8. **Closed - not proceeding** — record a concise reason and whether a permission-based future follow-up is appropriate.

Use a separate **Partner referrals** pipeline only when referral/co-delivery activity becomes frequent enough to justify it. Do not mix a partner lead with the partner's end-customer contact unless there is a clear, lawful reason and permission to record it.

## 3. Contact and deal fields

Capture only what is useful for a business conversation.

**Contact / organisation**
- Contact name and business email
- Organisation name and public website (if supplied)
- Country and time zone
- Industry / organisation type
- Role in the buying decision (if known)
- Approximate team-size band
- Enquiry source (website form, direct email, referral, event, other)
- Date received and last meaningful interaction
- Marketing permission / lawful-contact basis and opt-out status, where applicable

**Deal**
- Service requested (default: 90-minute small-team awareness workshop)
- Main learning need, in non-sensitive terms
- Preferred delivery window
- Fit status: good fit / needs clarification / out of scope
- Estimated value only after a real fee has been discussed
- Current stage, owner and next action date
- Proposal link stored in an access-controlled workspace, not a public repository

Never request or store passwords, MFA codes, private keys, seed phrases, recovery phrases, identity documents, payment-card data, remote-access credentials, confidential customer records or raw incident evidence in the CRM.

## 4. Qualification checklist

Before arranging a discovery call, confirm:

- Is the enquiry from a real organisation or individual with a relevant learning need?
- Does the request match cybersecurity-awareness education and the published workshop scope?
- What country and time zone are involved?
- What is the approximate participant count?
- Who will approve the engagement and coordinate participants?
- What outcome does the buyer want participants to learn?
- Is the requested date practical?
- Are payment, contracting, tax and any cross-border requirements understood before a proposal is accepted?

**Out of scope:** requests for penetration testing, vulnerability scanning, forensic investigation, incident response, managed security, compliance certification, guaranteed breach prevention, or cryptocurrency recovery. Refer these to a suitably qualified provider where appropriate; do not imply RHP can deliver them under the awareness workshop.

A simple internal fit score can help prioritise follow-up: award 0–2 points each for service fit, clear business need, access to a decision-maker, realistic timing and a complete enquiry. A score is a prioritisation aid only, not a prediction of conversion.

## 5. Website-to-CRM operating procedure

1. Keep the public enquiry CTA on `https://redeemedhackerpro.com/work-with-us.html`.
2. In the Google Form, confirm it asks only for the fields above and displays a clear privacy notice and the warning not to submit sensitive information.
3. Restrict Google Form response access to authorised RHP operators. Check who owns the form and where response notifications are delivered.
4. Verify that `support@redeemedhackerpro.com` can both send and receive messages and that someone checks it. Do not rely on this address in campaigns until this test succeeds.
5. Connect the form to HubSpot only through a supported, authorised integration or an approved automation provider. Test with a dummy enquiry first. Do not expose an API token in the website or repository.
6. Until the connection is tested, manually create a CRM contact and deal from each legitimate enquiry. Record the source and the date; do not upload an entire contact list without a lawful basis.
7. Send a human-reviewed acknowledgement. Confirm fit before preparing a proposal.
8. Record the next action and due date after every meaningful interaction.

The existing website form/email links are not proof of a working CRM integration. No form, mailbox, payment account or CRM connection is changed by this repository guide.

## 6. Ethical international outreach

Prioritise warm introductions and organisations with a clear fit:
- small digital-first businesses and online retailers;
- web, creative and digital-marketing agencies;
- small IT support / managed service providers as referral partners;
- business advisers, training providers and business communities.

For each prospect, document why the organisation is relevant using public business information. Draft a short individual message that identifies the sender, explains the specific relevance, describes the 90-minute educational offer accurately, links to the business page and provides a simple way to decline further contact.

Follow the applicable privacy and electronic-marketing rules in the sender's and recipient's jurisdictions. Use only appropriate business contact details, respect platform terms, honour opt-outs and suppression requests, and do not scrape private data, buy questionable lists, send repetitive bulk messages, mass-DM Discord users or post unsolicited promotions in unrelated communities. Keep outreach human-reviewed; do not enable automatic sending until consent/legal basis, sender identity, deliverability and opt-out handling are verified.

### Suggested first-touch email

**Subject:** Practical cybersecurity-awareness session for [Organisation]

Hello [Name],

I’m contacting you from Redeemed Hacker Pro because [brief, genuine reason this organisation may find the topic relevant].

We provide a 90-minute live online cybersecurity-awareness workshop for small teams, covering phishing and impersonation, account protection, safe information handling and reporting concerns.

If staff awareness training is relevant to your plans, you can review the scope here:
https://redeemedhackerpro.com/work-with-us.html

Would a brief conversation be useful? If this is not relevant, please let me know and I will not follow up.

Kind regards,
Redeemed Hacker Pro
support@redeemedhackerpro.com

## 7. Follow-up rhythm

- **Day 0:** acknowledge a genuine inbound enquiry within the stated business response target, once that target is set.
- **After discovery:** send a written proposal only when scope, facilitator capability, delivery date and commercial terms are clear.
- **After proposal:** one courteous follow-up on the agreed date; a second only if appropriate and permitted.
- **No response / opt-out:** close or suppress the record as appropriate. Do not keep sending messages.
- **After delivery:** request feedback and permission before using any testimonial, logo or customer name publicly.

Do not advertise guaranteed results, fixed international availability, certifications, client counts or case studies unless RHP can substantiate them.

## 8. Weekly operating dashboard

Review these numbers once a week:
- new inbound enquiries by source and country;
- qualified enquiries;
- discovery conversations held;
- proposals sent;
- engagements won and lost;
- median time to first response;
- reasons enquiries were not a fit;
- referral introductions and partner conversations;
- opt-outs / complaints (target: promptly handled, never ignored).

Use the numbers to improve the offer and the website. Do not optimise for raw message volume or number of posts.

## 9. Activation checklist

- [ ] Create or choose the private HubSpot workspace and enable multi-factor authentication.
- [ ] Create the **RHP Business Training** pipeline and fields above.
- [ ] Confirm the Google Form owner, response permissions, privacy notice and notification destination.
- [ ] Test sending and receiving from `support@redeemedhackerpro.com`.
- [ ] Connect the form to HubSpot using an authorised integration; test with dummy data.
- [ ] Add one test contact and deal, move it through the stages, and verify access controls.
- [ ] Confirm the business page and enquiry link work on desktop and mobile.
- [ ] Start with a small, relevant outreach batch and review each message manually.
- [ ] Review the pipeline and metrics weekly.

**Important:** HubSpot connection, email verification, form configuration, data-protection review and outreach approval require action in the relevant provider accounts. This guide does not create those accounts, configure credentials or send messages.
