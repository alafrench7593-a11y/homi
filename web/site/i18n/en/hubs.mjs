/** Download, Pricing and About pages (English). Same facts as the French pages (web/site/hubs.mjs). */
export const HUBS = [
  { key: 'download', slug: 'download', name: 'Download HOMI', title: 'Download HOMI on the App Store (iPhone) | HOMI',
    desc: 'HOMI is available on the App Store for iPhone: free download, Premium subscription with a 3-day trial subject to eligibility. Also usable in the browser.',
    eyebrow: 'Download', h1: ['Download HOMI.', 'Available on the App Store.'], shot: 'accueil',
    lead: 'HOMI has been available on iPhone since 28 November 2026. The download is free; your account and your data are the same on iPhone and in the browser.',
    cta: [['Download on the App Store', '{{APPSTORE}}'], ['Open HOMI in the browser', '/app']],
    sections: [
      ['On iPhone', ['Tap “Download on the App Store”, then “Get”.', 'Sign in with your HOMI account or create one.', 'Invite the other parent from the app: they join the household with a code.']],
      ['On Android and computer', ['HOMI works in recent versions of Chrome, Edge, Firefox and Safari.', 'On Android, the browser menu offers “Add to home screen”.']],
      ['Subscription', ['The download is free; HOMI Premium unlocks every tool.', 'Prices and free trial: see the Pricing page; the price charged is the one shown by the App Store.']],
    ],
    faq: [
      ['Is HOMI available on the App Store?', 'Yes, HOMI has been available on the App Store for iPhone since 28 November 2026, as a free download.'],
      ['Do I need an account to use HOMI?', 'Yes, an account lets you find your data on all your devices and share it with the members of your household that you invite.'],
    ] },
  { key: 'pricing', slug: 'pricing', name: 'Pricing', title: 'HOMI Premium pricing — monthly, 6 months or yearly, 3-day free trial',
    desc: 'HOMI Premium plans: €14.99 per month, €69.99 for 6 months or €119.99 per year, with a 3-day free trial subject to eligibility. One subscription covers the whole household.',
    eyebrow: 'Pricing', h1: ['One subscription.', 'The whole family.'], shot: 'outils',
    lead: 'HOMI Premium unlocks every tool, for you and the other parent. The subscription is managed by the App Store and can be cancelled at any time.',
    cta: [['Download on the App Store', '{{APPSTORE}}'], ['See the features', '{{P}}/features']],
    extra: `<section class="chapter tight" aria-labelledby="t-plans"><div class="wrap"><h2 id="t-plans" class="h2">The plans</h2><ul class="plans">
<li class="card plan plan-best"><p class="plan-badge">Best value</p><h3>Yearly</h3><p class="plan-price">€119.99<span> / year</span></p><p class="plan-eq">about €10 per month, −33% compared with monthly</p></li>
<li class="card plan"><h3>6 months</h3><p class="plan-price">€69.99<span> / 6 months</span></p><p class="plan-eq">about €11.67 per month, −22%</p></li>
<li class="card plan"><h3>Monthly</h3><p class="plan-price">€14.99<span> / month</span></p><p class="plan-eq">no minimum term</p></li>
</ul><p class="fine">3-day free trial on every plan, subject to the App Store’s eligibility conditions. Prices in euros including VAT; outside the euro area, and in every case, the price charged is the one shown by the App Store at the time of purchase.</p></div></section>`,
    sections: [
      ['Included in Premium', ['Every HOMI tool: pregnancy, baby, child, family organisation, couple, community.', 'Shared with the other parent in the household.', 'Aura online with an active subscription, within the plan’s usage limit (not included during the trial).']],
      ['Always free', ['Emergency numbers and pages.', 'Official product recall alerts.', 'Export and deletion of your data.']],
      ['Renewal', ['The subscription renews automatically at the end of each period.', 'Cancel at any time in your Apple ID settings, at least 24 hours before renewal.', 'If you do not cancel before the end of the trial, the chosen plan is charged.']],
    ],
    faq: [
      ['How much does HOMI cost?', 'HOMI Premium costs €14.99 per month, €69.99 for 6 months or €119.99 per year, with a 3-day free trial subject to eligibility.'],
      ['Does the subscription cover both parents?', 'Yes, one subscription is shared with the other parent in the household.'],
      ['How do I cancel?', 'In your Apple ID settings, under Subscriptions, at least 24 hours before the renewal date.'],
      ['Is Aura included during the trial?', 'No: the trial gives access to the tools; Aura online requires an active subscription.'],
    ] },
  { key: 'about', slug: 'about', name: 'About HOMI', title: 'About HOMI — the app for all of family life',
    desc: 'HOMI is a French family app that brings together pregnancy, baby and child tracking, household organisation and Aura, an assistant who is not a healthcare professional.',
    eyebrow: 'About', h1: ['HOMI, in short.', 'What it is, who publishes it.'], shot: 'accueil',
    lead: 'HOMI is an app that brings together the tools of family life in a single space shared by the household: from contraception and trying for a baby up to your child’s 10th birthday.',
    cta: [['See the features', '{{P}}/features'], ['Contact us', '{{P}}/contact']],
    sections: [
      ['What HOMI is', ['A family app: pregnancy, baby, child, household organisation, couple and community.', '{{TOOL_COUNT}} real tools, on iPhone (App Store) and in the browser.', 'Available in French, English, Spanish, German and Italian.']],
      ['Reach us', ['Contact: homixyz@gmail.com · Instagram: @homi_famille.', 'Information about the publisher: Legal notice page.']],
      ['Our principles', ['HOMI is not a medical device and does not replace a healthcare professional.', 'Aura, the assistant, makes no diagnosis and never calculates a medicine dose.', 'A family’s data is only shared with the household members it invites.']],
    ],
    faq: [
      ['What is HOMI?', 'HOMI is a family app that brings together pregnancy, baby and child tracking, household organisation (tasks, calendar, hand-over between parents) and an assistant, Aura, in a space shared by the family.'],
      ['How do I contact HOMI?', 'By email at homixyz@gmail.com or through the contact page of the website. Legal information about the publisher is in the legal notice.'],
      ['Is HOMI a medical tool?', 'No. HOMI helps you log things and get organised; it does not make diagnoses and does not replace a healthcare professional.'],
      ['Which devices can I use HOMI on?', 'On iPhone with the App Store app, and in any recent browser on a phone or computer.'],
    ] },
];
