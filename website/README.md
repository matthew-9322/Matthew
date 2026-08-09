# Denbighshire Leisure — new website

A rebuild of denbighshireleisure.co.uk as a fast, accessible, mobile-first static site.
No build step, no framework, no external requests — open `index.html` in a browser
and it works.

```
website/
├── index.html          Home
├── centres.html        All 8 leisure centres, filterable
├── timetable.html      Full class timetable, filterable by day/centre/class
├── instructors.html    Instructor spaces for every centre  ← see below
├── swimming.html       Pools, Learn to Swim, aqua classes
├── attractions.html    SC2, Ninja TAG, Nova, Rhyl Pavilion, 1891, venue hire
├── memberships.html    Plans, prices, comparison, terms
├── contact.html        Centre directory, enquiry form, FAQs, accessibility
└── assets/
    ├── css/styles.css  One stylesheet — design tokens at the top
    └── js/
        ├── data.js     ALL site content lives here
        └── site.js     Rendering + behaviour
```

## Editing content

`assets/js/data.js` is the single source of truth. Change it and every page that
uses that content updates. You never need to touch HTML to change a phone number,
add a class or publish an instructor.

| What | Where in `data.js` |
| --- | --- |
| Centres, addresses, phones, hours, facilities | `centres` |
| SC2 / Nova / Pavilion / venue hire | `attractions` |
| Membership plans and prices | `memberships` |
| Instructor spaces | `ROLES`, `ROSTER`, `instructors` |
| Class timetable | `timetable`, `classTypes` |
| Swim stages and session types | `swimStages`, `swimSessions` |
| FAQs | `faqs` |

## Instructor spaces

Every instructor position at every centre has a reserved space on
`instructors.html` — 94 of them as it stands. Each one shows the role, the centre
and the specialisms, so members can see who covers what even before a profile is
written. Unfilled spaces render as a clearly-marked "profile coming soon" card
carrying a space reference such as `rhyl-pt-1`.

**To publish a profile**, find the matching object in the `instructors` array (or
match on the space reference shown on the card) and fill in the blank fields:

```js
{
  id: 'rhyl-pt-1',
  centre: 'rhyl',
  role: 'Personal Trainer',
  type: 'pt',
  specialisms: ['1-2-1 coaching', 'Fat loss & strength'],

  name:    'Full name',                       // publishes the card
  photo:   'assets/img/team/full-name.jpg',   // 4:3 crop works best
  bio:     'One or two sentences.',
  quals:   ['Level 3 Personal Trainer', 'First aid'],
  teaches: ['Club Cycle', 'Body Conditioning'],
  email:   '',                                // optional; falls back to the centre
  phone:   ''
}
```

As soon as `name` is set the card switches from a reserved space to a published
profile, the "profiles published" counter goes up, and the profile appears under
the "Published profiles only" filter.

**To add or remove positions**, edit `ROSTER` — it maps each centre to a list of
role keys from `ROLES`. Repeating a key creates another space (`gym`, `gym`, `gym`
gives three gym instructor spaces). Add a new kind of role by adding an entry to
`ROLES` first. The page, the counters and the filters all rebuild themselves.

## Before this goes live

The live site was not reachable from the build environment, so the following were
reconstructed from public sources and should be checked against your own records:

- **Opening hours** are indicative. Each centre card says so and asks visitors to
  confirm — replace them in `centres[].hours` with the real reception hours.
- **The class timetable** in `timetable` is a realistic weekly pattern, not the
  live one. Replace the rows with your current timetable before launch.
- **Membership prices**: Premium Plus (£49/£44), Premium (£42/£37), Premium Plus
  Joint (£98) and the £25 joining fee are from published sources. Core Gym,
  Over 60s Off-Peak and Junior show "price on request" until you fill in
  `monthly`/`concession` and remove `poa: true`.
- **Nova Prestatyn's postcode** and a handful of centre email addresses should be
  verified.
- Links to a booking system, the Manage my Membership portal and the swim parent
  portal are placeholders pointing at internal pages — repoint them when you have
  the URLs.

## Features

- **Mobile-first**, verified with no horizontal overflow from 360px to 1600px.
- **Accessible**: skip link, visible focus rings, 48px touch targets, ARIA on all
  controls, `aria-live` result counts, keyboard-dismissable drawer and modal,
  respects `prefers-reduced-motion`, and readable at 200% zoom.
- **Dark mode**, following the system setting with a manual override that persists.
- **Bilingual chrome**: navigation, buttons and key headings switch to Welsh via
  `data-cy` attributes, with an honest banner saying full body-copy translation is
  still to come. To translate more, add `data-cy="…"` to any element.
- **Live "open now"** status computed from each centre's hours.
- **Deep links**: `timetable.html?centre=rhyl`, `instructors.html?centre=denbigh`.
- **Print styles** so a timetable prints cleanly for a noticeboard.

## Hosting

It is a static site — any web host, GitHub Pages, Netlify or an S3 bucket will do.
Copy the `website/` directory to the web root. No server-side code, no database.
