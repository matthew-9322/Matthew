# jordztravels — landing page

A single-file, dependency-free landing page for the **Jordan | Escape the 9–5**
brand ([@jordztravels](https://instagram.com/jordztravels)). It exists to turn
Instagram profile traffic into completed applications on the JotForm.

## Files

```
website/
  index.html      the whole site (HTML + CSS + one line of JS, no build step)
  assets/         images go here
```

## Viewing it locally

Open `index.html` in a browser, or serve the folder:

```bash
python -m http.server -d website 8000   # then visit http://localhost:8000
```

## Publishing

No build step, so any static host works — GitHub Pages, Netlify, Vercel or
Cloudflare Pages. For GitHub Pages, point the Pages source at this folder on the
default branch.

## What to replace before it goes live

| Where | What |
|---|---|
| `.frame > .ph` (hero and story) | Swap each placeholder `<div class="ph">` for `<img src="assets/hero.jpg" alt="Jordan">`. Both frames are 4:5, the same crop Instagram uses. |
| `assets/og-image.jpg` | A 1200×630 image for link previews in DMs and messaging apps. |
| Story section | The copy is written from the public bio (`from homeless shelter → different life`) and is deliberately non-specific. Replace it with Jordan's own words. |
| Results section | Commented out in `index.html` on purpose — see below. |

## Two deliberate omissions

**No earnings figures, testimonials or "proof" screenshots.** The Instagram grid
has `PROOF` and `RESULTS` content, but none of it can be reproduced here without
the real underlying screenshots and permission from the people in them.
Publishing invented numbers or quotes would be false advertising. The results
section is left as an HTML comment marking where real, permissioned material
goes.

**An income disclaimer is in the footer and should stay there.** Second-income
and business-opportunity marketing is regulated in most countries — in the UK
the CAP/BCAP codes and the ASA, in the US the FTC's Business Opportunity Rule
and endorsement guidelines. Unqualified income claims are the single most common
way pages like this get complaints upheld against them. If real earnings figures
are added later, the disclaimer needs to sit visibly alongside them, not just in
the footer.

Worth a look from someone who knows the specific programme's compliance rules
before it goes live.

## Structure

Hero → story → what I do → who it's for (and who it isn't) → how it works
→ FAQ → apply. Every call to action points at one of two places: the JotForm
(`form.jotform.com/253114882536358`) or an Instagram DM. A sticky bar keeps the
apply button on screen on mobile, which is where nearly all the traffic will
come from.
