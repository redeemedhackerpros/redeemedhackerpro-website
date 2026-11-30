# Content editorial standards

Redeemed Hacker Pro publishes practical cybersecurity and digital-safety education. The purpose of the publishing workflow is to prepare material for human review, not to create volume for its own sake.

## Audience and subject focus

Prioritize useful guidance that supports the agency's actual service areas:
- Cryptocurrency transaction education and wallet safety
- Scam, phishing, impersonation, and fraudulent recovery awareness
- Personal account, email, device, and privacy protection
- Small-business account security and awareness training
- Safe evidence preservation and incident-readiness basics

## Accuracy and safety

- Explain what is known and distinguish facts from assumptions.
- Do not guarantee asset recovery, transaction reversals, or a security outcome.
- Do not imply that a transaction hash proves a real-world person's identity or control of a wallet.
- Never ask for passwords, one-time codes, seed phrases, private keys, remote-access credentials, or unrelated identity documents.
- Give advice that does not encourage unauthorized access, surveillance, retaliation, or unsafe testing.
- For platform-specific or time-sensitive instructions, verify current official documentation before publishing.
- Use official provider and regulator sources where a claim needs substantiation. Do not invent certifications, affiliations, licenses, statistics, or regulatory claims.

## Originality and frequency

- Publish each topic from the topic bank once. Do not create multiple near-identical pages by changing only the date or generic title prefix.
- Add a genuinely distinct topic or update an existing article with materially useful new information before revisiting a subject.
- The scheduled workflow runs twice weekly and opens a review pull request. It does not publish directly to the live website.
- If a content-review pull request is already open, leave it unchanged rather than overwrite material that is waiting for review.
- Prefer a small number of useful articles over repetitive daily volume.

## Human review before publication

Review each generated post for:
1. Technical accuracy and any required current-source verification.
2. Clear, plain-language explanation and one practical action.
3. Correct fit with Redeemed Hacker Pro's actual service scope.
4. No credentials requested and no unsubstantiated recovery or security promises.
5. An original angle that does not duplicate an existing article.
6. A useful title and description that reflect the substance of the page.

Generated posts are drafts until a reviewer checks them and merges the content pull request.


## Subject-level duplicate prevention

The scheduled publishing script checks more than exact content hashes:
- Normalize topic names and article headings, removing standard editorial title prefixes.
- Reject a topic already present in the published manifest or an existing article heading.
- Reject candidates whose curated `subject_group` is already represented in the published history. Use a shared group only when two topic ideas genuinely cover the same subject (for example, reviewing app permissions and reviewing connected-app access).
- Apply conservative near-duplicate matching to catch minor wording changes without blocking every article in the same category.
- Run the duplicate-detection unit tests as part of the site-integrity workflow.

A new topic should add a genuinely different user problem, decision, or practical action. Do not evade a duplicate check by changing only the title prefix or a few words.
