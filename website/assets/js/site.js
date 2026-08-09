/* =========================================================================
   Denbighshire Leisure — site behaviour
   Vanilla JS, no dependencies. Renders shared chrome + page content.
   ========================================================================= */

(function () {
  'use strict';

  const D = window.DLL;
  const page = document.body.dataset.page || 'home';

  /* ------------------------------------------------------------------ */
  /* Small helpers                                                       */
  /* ------------------------------------------------------------------ */
  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    }[c]));
  }

  function initials(str) {
    return String(str || '')
      .split(/\s+/)
      .filter(w => /^[a-zA-Z]/.test(w))   // skip "&", numbers and punctuation
      .slice(0, 2)
      .map(w => w[0])
      .join('')
      .toUpperCase();
  }

  function slug(s) {
    return String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  }

  function telHref(phone) { return 'tel:' + String(phone).replace(/\s+/g, ''); }

  /* ------------------------------------------------------------------ */
  /* Icons                                                               */
  /* ------------------------------------------------------------------ */
  const ICONS = {
    pin: '<path d="M12 21s7-5.5 7-11a7 7 0 1 0-14 0c0 5.5 7 11 7 11Z"/><circle cx="12" cy="10" r="2.6"/>',
    phone: '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2Z"/>',
    mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 7 10 6 10-6"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M8 3v4M16 3v4M3 11h18"/>',
    swim: '<path d="M2 18c2 0 2-1.5 4-1.5S8 18 10 18s2-1.5 4-1.5S16 18 18 18s2-1.5 4-1.5"/><path d="M6 13.5 12 9l4 3"/><circle cx="17" cy="6" r="2"/>',
    dumbbell: '<path d="M6.5 6.5v11M17.5 6.5v11M3 9.5v5M21 9.5v5M6.5 12h11"/>',
    users: '<path d="M16 20v-1.5a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4V20"/><circle cx="9.5" cy="7" r="3.2"/><path d="M21 20v-1.5a4 4 0 0 0-3-3.8"/><path d="M16 4.2a3.2 3.2 0 0 1 0 5.6"/>',
    ticket: '<path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a2.5 2.5 0 0 0 0 5v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a2.5 2.5 0 0 0 0-5Z"/><path d="M13 5v14" stroke-dasharray="2 3"/>',
    card: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    star: '<path d="m12 3 2.6 5.6 6 .8-4.4 4.2 1.1 6.1L12 16.8 6.7 19.7l1.1-6.1L3.4 9.4l6-.8Z"/>',
    heart: '<path d="M12 20s-7-4.5-7-9.4A4.1 4.1 0 0 1 12 7.6a4.1 4.1 0 0 1 7 3c0 4.9-7 9.4-7 9.4Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    moon: '<path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/>',
    menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
    theatre: '<path d="M3 6h18v6a6 6 0 0 1-12 0"/><path d="M9 6V4h6v2"/><path d="M15 12a6 6 0 0 0 6 6"/>',
    check: '<path d="m5 13 4 4L19 7"/>',
    accessible: '<circle cx="12" cy="4.5" r="1.8"/><path d="M6 8.5h12M12 8.5v6M12 14.5l-3 5M12 14.5l3 5"/>'
  };

  function icon(name, cls) {
    return '<svg class="' + (cls || '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      (ICONS[name] || '') + '</svg>';
  }

  /* ------------------------------------------------------------------ */
  /* Theme                                                               */
  /* ------------------------------------------------------------------ */
  const Theme = {
    key: 'dll-theme',
    get() { return localStorage.getItem(this.key); },
    apply(mode) {
      if (mode === 'dark' || mode === 'light') document.documentElement.dataset.theme = mode;
      else delete document.documentElement.dataset.theme;
      const dark = document.documentElement.dataset.theme === 'dark';
      const btn = $('#theme-toggle');
      if (btn) {
        btn.innerHTML = icon(dark ? 'sun' : 'moon');
        btn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
      }
      const dbtn = $('#drawer-theme');
      if (dbtn) dbtn.textContent = dark ? 'Light mode' : 'Dark mode';
    },
    toggle() {
      const now = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      localStorage.setItem(this.key, now);
      this.apply(now);
    },
    init() {
      const saved = this.get();
      if (saved) this.apply(saved);
      else if (window.matchMedia('(prefers-color-scheme: dark)').matches) this.apply('dark');
      else this.apply('light');
    }
  };

  /* ------------------------------------------------------------------ */
  /* Bilingual chrome (Welsh Language Standards)                         */
  /* Elements carrying data-cy swap when Cymraeg is selected.            */
  /* ------------------------------------------------------------------ */
  const Lang = {
    key: 'dll-lang',
    current: 'en',
    apply(lang) {
      this.current = lang === 'cy' ? 'cy' : 'en';
      document.documentElement.lang = this.current === 'cy' ? 'cy' : 'en-GB';
      $$('[data-cy]').forEach(el => {
        if (!el.dataset.en) el.dataset.en = el.textContent;
        el.textContent = this.current === 'cy' ? el.dataset.cy : el.dataset.en;
      });
      const label = this.current === 'cy' ? 'English' : 'Cymraeg';
      const btn = $('#lang-toggle');
      if (btn) {
        btn.textContent = label;
        btn.setAttribute('aria-label', this.current === 'cy' ? 'Switch to English' : 'Newid i’r Gymraeg');
      }
      const dbtn = $('#drawer-lang');
      if (dbtn) dbtn.textContent = label;
      const banner = $('#lang-note');
      if (banner) banner.hidden = this.current !== 'cy';
    },
    toggle() {
      const next = this.current === 'cy' ? 'en' : 'cy';
      localStorage.setItem(this.key, next);
      this.apply(next);
    },
    init() { this.apply(localStorage.getItem(this.key) || 'en'); }
  };

  /* ------------------------------------------------------------------ */
  /* Shared chrome: header + footer                                      */
  /* ------------------------------------------------------------------ */
  const NAV = [
    { href: 'index.html', label: 'Home', cy: 'Hafan', key: 'home' },
    { href: 'centres.html', label: 'Centres', cy: 'Canolfannau', key: 'centres' },
    { href: 'timetable.html', label: 'Timetable', cy: 'Amserlen', key: 'timetable' },
    { href: 'instructors.html', label: 'Instructors', cy: 'Hyfforddwyr', key: 'instructors' },
    { href: 'swimming.html', label: 'Swimming', cy: 'Nofio', key: 'swimming' },
    { href: 'attractions.html', label: 'Attractions', cy: 'Atyniadau', key: 'attractions' },
    { href: 'memberships.html', label: 'Membership', cy: 'Aelodaeth', key: 'memberships' },
    { href: 'contact.html', label: 'Contact', cy: 'Cysylltu', key: 'contact' }
  ];

  function navLinks(opts) {
    const items = (opts && opts.all) ? NAV : NAV.filter(n => n.key !== 'home'); // the logo is the home link
    return items.map(n =>
      '<a href="' + n.href + '" data-cy="' + esc(n.cy) + '"' +
      (n.key === page ? ' aria-current="page"' : '') + '>' + esc(n.label) + '</a>'
    ).join('');
  }

  function renderHeader() {
    const host = $('#site-header');
    if (!host) return;
    host.className = 'site-header';
    host.innerHTML =
      '<div class="wrap header-bar">' +
        '<a class="brand" href="index.html">' +
          '<span class="brand__mark" aria-hidden="true">DL</span>' +
          '<span class="brand__text">Denbighshire Leisure<small data-cy="Hamdden Sir Ddinbych">Hamdden Sir Ddinbych</small></span>' +
        '</a>' +
        '<nav class="nav" aria-label="Main">' + navLinks() + '</nav>' +
        '<div class="header-tools">' +
          '<button class="icon-btn lang-btn" id="lang-toggle" type="button">Cymraeg</button>' +
          '<button class="icon-btn" id="theme-toggle" type="button" aria-label="Switch theme"></button>' +
          '<a class="btn btn--accent btn--sm header-cta" href="memberships.html#join" data-cy="Ymunwch heddiw">Join today</a>' +
          '<button class="icon-btn nav-toggle" id="nav-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="drawer">' + icon('menu') + '</button>' +
        '</div>' +
      '</div>';

    const drawer = document.createElement('div');
    drawer.className = 'drawer';
    drawer.id = 'drawer';
    drawer.dataset.open = 'false';
    drawer.innerHTML =
      '<div class="drawer__scrim" data-close></div>' +
      '<div class="drawer__panel" role="dialog" aria-modal="true" aria-label="Menu">' +
        '<div class="drawer__head">' +
          '<strong>Menu</strong>' +
          '<button class="icon-btn" type="button" data-close aria-label="Close menu">' + icon('close') + '</button>' +
        '</div>' +
        navLinks({ all: true }) +
        '<div class="drawer__tools">' +
          '<button class="btn btn--sm btn--ghost" type="button" id="drawer-lang">Cymraeg</button>' +
          '<button class="btn btn--sm btn--ghost" type="button" id="drawer-theme">Dark mode</button>' +
        '</div>' +
        '<a class="btn btn--accent" href="memberships.html#join" data-cy="Ymunwch heddiw">Join today</a>' +
        '<a class="btn btn--ghost" href="contact.html#find" data-cy="Dod o hyd i ganolfan">Find a centre</a>' +
      '</div>';
    document.body.appendChild(drawer);

    $('#nav-toggle').addEventListener('click', () => openDrawer(true));
    $$('[data-close]', drawer).forEach(b => b.addEventListener('click', () => openDrawer(false)));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') openDrawer(false); });

    $('#theme-toggle').addEventListener('click', () => Theme.toggle());
    $('#lang-toggle').addEventListener('click', () => Lang.toggle());
    $('#drawer-theme').addEventListener('click', () => Theme.toggle());
    $('#drawer-lang').addEventListener('click', () => Lang.toggle());
  }

  function openDrawer(open) {
    const d = $('#drawer');
    if (!d) return;
    d.dataset.open = open ? 'true' : 'false';
    document.body.style.overflow = open ? 'hidden' : '';
    const t = $('#nav-toggle');
    if (t) t.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) { const first = $('.drawer__panel a', d); if (first) first.focus(); }
    else if (t) t.focus();
  }

  function renderFooter() {
    const host = $('#site-footer');
    if (!host) return;
    host.className = 'site-footer';
    const centreLinks = D.centres.slice(0, 8)
      .map(c => '<li><a href="centres.html#' + c.id + '">' + esc(c.name.replace(' Leisure Centre', '')) + '</a></li>').join('');
    host.innerHTML =
      '<div class="wrap">' +
        '<div class="footer-grid">' +
          '<div class="footer-brand">' +
            '<a class="brand" href="index.html" style="color:#fff">' +
              '<span class="brand__mark" aria-hidden="true">DL</span>' +
              '<span class="brand__text" style="color:#fff">Denbighshire Leisure<small style="color:rgba(255,255,255,.6)">Hamdden Sir Ddinbych</small></span>' +
            '</a>' +
            '<p>High quality, accessible leisure across Denbighshire — improving the wellbeing of our residents and visitors.</p>' +
            '<div class="social">' +
              '<a href="#" aria-label="Facebook"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3.1h-3.1V7.9c0-.9.25-1.5 1.55-1.5h1.65V3.6A22 22 0 0 0 14.3 3.5c-2.4 0-4 1.45-4 4.1v2.3H7.6V13h2.7v8Z"/></svg></a>' +
              '<a href="#" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="3.8"/><circle cx="17" cy="7" r="1.1" fill="currentColor"/></svg></a>' +
              '<a href="#" aria-label="X"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 3h3l-6.6 7.5L21.8 21h-6l-4.7-6-5.4 6H2.7l7-8L2.2 3h6.2l4.2 5.6ZM16.4 19.2h1.7L7.7 4.7H5.9Z"/></svg></a>' +
            '</div>' +
          '</div>' +
          '<div><h3 data-cy="Canolfannau">Centres</h3><ul>' + centreLinks + '</ul></div>' +
          '<div><h3 data-cy="Gweithgareddau">Activities</h3><ul>' +
            '<li><a href="timetable.html">Class timetable</a></li>' +
            '<li><a href="swimming.html">Swimming &amp; lessons</a></li>' +
            '<li><a href="instructors.html">Our instructors</a></li>' +
            '<li><a href="attractions.html">Attractions &amp; venues</a></li>' +
            '<li><a href="memberships.html">Memberships</a></li>' +
          '</ul></div>' +
          '<div><h3 data-cy="Help">Help</h3><ul>' +
            '<li><a href="contact.html">Contact us</a></li>' +
            '<li><a href="contact.html#faqs">FAQs</a></li>' +
            '<li><a href="memberships.html#manage">Manage my membership</a></li>' +
            '<li><a href="contact.html#accessibility">Accessibility</a></li>' +
            '<li><a href="contact.html#feedback">Feedback &amp; complaints</a></li>' +
          '</ul></div>' +
        '</div>' +
        '<div class="footer-bottom">' +
          '<span>&copy; ' + new Date().getFullYear() + ' Denbighshire Leisure Ltd</span>' +
          '<nav aria-label="Legal">' +
            '<a href="contact.html#terms">Membership terms</a>' +
            '<a href="contact.html#privacy">Privacy</a>' +
            '<a href="contact.html#accessibility">Accessibility statement</a>' +
          '</nav>' +
        '</div>' +
      '</div>';
  }

  /* ------------------------------------------------------------------ */
  /* Opening hours → "open now"                                          */
  /* ------------------------------------------------------------------ */
  const DAY_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  function hoursForToday(centre) {
    const today = DAY_NAMES[new Date().getDay()];
    for (const [label, value] of centre.hours) {
      const parts = label.split('–').map(s => s.trim());
      if (parts.length === 2) {
        const a = DAY_NAMES.indexOf(parts[0]);
        const b = DAY_NAMES.indexOf(parts[1]);
        const t = DAY_NAMES.indexOf(today);
        if (a > -1 && b > -1 && t >= a && t <= b) return value;
      } else if (label === today) {
        return value;
      }
    }
    return null;
  }

  function openState(centre) {
    const v = hoursForToday(centre);
    if (!v || /closed/i.test(v)) return { open: false, text: 'Closed today' };
    const m = v.match(/(\d{2}):(\d{2}).*?(\d{2}):(\d{2})/);
    if (!m) return { open: false, text: v };
    const now = new Date();
    const mins = now.getHours() * 60 + now.getMinutes();
    const start = +m[1] * 60 + +m[2];
    const end = +m[3] * 60 + +m[4];
    return mins >= start && mins < end
      ? { open: true, text: 'Open now · until ' + m[3] + ':' + m[4] }
      : { open: false, text: 'Today ' + v };
  }

  /* ------------------------------------------------------------------ */
  /* Enquiry modal (used by instructor + PT cards)                       */
  /* ------------------------------------------------------------------ */
  function ensureModal() {
    let dlg = $('#enquiry-modal');
    if (dlg) return dlg;
    dlg = document.createElement('dialog');
    dlg.className = 'modal';
    dlg.id = 'enquiry-modal';
    dlg.innerHTML =
      '<form method="dialog">' +
        '<div class="modal__head">' +
          '<h2 id="enquiry-title">Enquire</h2>' +
          '<button class="icon-btn modal__close" value="close" aria-label="Close">' + icon('close') + '</button>' +
        '</div>' +
        '<div class="modal__body" id="enquiry-body"></div>' +
      '</form>';
    document.body.appendChild(dlg);
    return dlg;
  }

  function openEnquiry(title, bodyHtml) {
    const dlg = ensureModal();
    $('#enquiry-title', dlg).textContent = title;
    $('#enquiry-body', dlg).innerHTML = bodyHtml;
    if (typeof dlg.showModal === 'function') dlg.showModal();
    else dlg.setAttribute('open', '');
  }

  /* ------------------------------------------------------------------ */
  /* Renderers — shared fragments                                        */
  /* ------------------------------------------------------------------ */
  function centreCard(c) {
    const st = openState(c);
    return '<article class="card card--link" id="' + c.id + '">' +
      '<div class="card__media card__media--' + c.accent + '">' + esc(c.name) + '</div>' +
      '<div class="tag-row">' +
        '<span class="tag ' + (st.open ? 'tag--open' : 'tag--closed') + '"><span class="dot"></span>' + esc(st.text) + '</span>' +
        (c.pool ? '<span class="tag tag--brand">Pool</span>' : '') +
      '</div>' +
      '<h3>' + esc(c.name) + '</h3>' +
      '<p>' + esc(c.blurb) + '</p>' +
      '<div class="centre__meta">' +
        '<div>' + icon('pin') + '<span>' + esc(c.address) + '</span></div>' +
        '<div>' + icon('phone') + '<a href="' + telHref(c.phone) + '">' + esc(c.phone) + '</a></div>' +
        '<div>' + icon('mail') + '<a href="mailto:' + esc(c.email) + '">' + esc(c.email) + '</a></div>' +
      '</div>' +
      '<details class="acc" style="margin-top:.4rem">' +
        '<summary>Opening hours &amp; facilities</summary>' +
        '<div class="acc__body">' +
          '<table style="min-width:0"><tbody>' +
            c.hours.map(h => '<tr><td>' + esc(h[0]) + '</td><td class="num">' + esc(h[1]) + '</td></tr>').join('') +
          '</tbody></table>' +
          '<p class="small muted" style="margin-top:.6rem">Hours can change for schools, events and holidays — please confirm with the centre before travelling.</p>' +
          '<ul class="facility-list" style="margin-top:.5rem">' +
            c.facilities.map(f => '<li class="tag">' + esc(f) + '</li>').join('') +
          '</ul>' +
          '<p class="small" style="margin-top:.8rem"><strong>Access:</strong> ' + c.access.map(esc).join(' · ') + '</p>' +
        '</div>' +
      '</details>' +
      '<div class="card__foot">' +
        '<a class="btn btn--sm" href="timetable.html?centre=' + c.id + '">Timetable</a>' +
        '<a class="btn btn--sm btn--ghost" href="instructors.html?centre=' + c.id + '">Meet the team</a>' +
        '<a class="btn btn--sm btn--ghost" href="' + c.map + '" target="_blank" rel="noopener">Directions</a>' +
      '</div>' +
    '</article>';
  }

  function personCard(p) {
    const c = D.centreById[p.centre];
    const named = !!p.name;
    // A published profile leads with the person; a reserved space leads with the role.
    const heading = named ? p.name : p.role;
    const sub = named ? p.role : 'Space reserved for this instructor';
    const photo = named && p.photo
      ? '<img src="' + esc(p.photo) + '" alt="' + esc(p.name) + '">'
      : '<span class="person__initials">' + esc(initials(named ? p.name : p.role)) + '</span>';

    return '<article class="person' + (named ? '' : ' person--vacant') + '" ' +
      'data-centre="' + p.centre + '" data-type="' + p.type + '" data-named="' + (named ? '1' : '0') + '" ' +
      'data-search="' + esc((p.name + ' ' + p.role + ' ' + p.specialisms.join(' ') + ' ' + (c ? c.name : '')).toLowerCase()) + '">' +
      '<div class="person__photo">' + photo +
        (named ? '' : '<span class="person__badge">Profile coming soon</span>') +
      '</div>' +
      '<div class="person__body">' +
        '<h3 class="person__name">' + esc(heading) + '</h3>' +
        '<p class="person__role">' + esc(sub) + '</p>' +
        '<span class="person__centre">' + icon('pin') + esc(c ? c.name : '') + '</span>' +
        (p.bio ? '<p class="person__bio">' + esc(p.bio) + '</p>' : '') +
        '<div class="tag-row">' + p.specialisms.map(s => '<span class="tag">' + esc(s) + '</span>').join('') + '</div>' +
        (p.quals && p.quals.length ? '<p class="small muted mb-0">' + p.quals.map(esc).join(' · ') + '</p>' : '') +
        (named ? '' : '<p class="small muted mb-0">Space ref <code>' + esc(p.id) + '</code></p>') +
        '<div class="person__foot">' +
          '<button class="btn btn--sm" type="button" data-enquire="' + p.id + '">' +
            (p.type === 'pt' ? 'Book a session' : 'Enquire') + '</button>' +
          (p.teaches && p.teaches.length
            ? '<a class="btn btn--sm btn--ghost" href="timetable.html?instructor=' + p.id + '">Classes</a>' : '') +
        '</div>' +
      '</div>' +
    '</article>';
  }

  function classRow(row) {
    const [day, time, mins, name, centreId, room, level, instructorId] = row;
    const c = D.centreById[centreId];
    const info = D.classTypes[name] || {};
    const inst = D.instructors.find(i => i.id === instructorId);
    const who = inst ? (inst.name || inst.role) : 'Team taught';
    return '<div class="tt-row" data-day="' + day + '" data-centre="' + centreId + '" data-class="' + esc(name) +
      '" data-cat="' + esc(info.cat || '') + '" data-instructor="' + esc(instructorId || '') + '">' +
      '<div class="tt-time">' + esc(time) + '<div class="tt-sub">' + mins + ' min</div></div>' +
      '<div><div class="tt-name">' + esc(name) + '</div><div class="tt-sub">' + esc(info.desc || '') + '</div></div>' +
      '<div class="tt-where">' + esc(c ? c.name : '') + '<div class="tt-sub">' + esc(room) + ' · ' + esc(who) + '</div></div>' +
      '<div class="tt-level"><span class="tag tag--brand">' + esc(level) + '</span></div>' +
    '</div>';
  }

  /* ------------------------------------------------------------------ */
  /* Page: Home                                                          */
  /* ------------------------------------------------------------------ */
  function renderHome() {
    const grid = $('#home-centres');
    if (grid) grid.innerHTML = D.centres.slice(0, 6).map(centreCard).join('');

    const att = $('#home-attractions');
    if (att) {
      att.innerHTML = D.attractions.slice(0, 4).map(a =>
        '<article class="card card--link">' +
          '<div class="card__media card__media--' + a.accent + '">' + esc(a.name) + '</div>' +
          '<div class="tag-row">' + a.tags.map(t => '<span class="tag">' + esc(t) + '</span>').join('') + '</div>' +
          '<h3>' + esc(a.name) + '</h3>' +
          '<p>' + esc(a.blurb) + '</p>' +
          '<div class="card__foot"><a class="btn btn--sm btn--ghost" href="attractions.html#' + a.id + '">More about ' + esc(a.name) + '</a></div>' +
        '</article>').join('');
    }

    const today = $('#home-today');
    if (today) {
      const dayIdx = (new Date().getDay() + 6) % 7; // Monday = 0
      const rows = D.timetable.filter(r => r[0] === dayIdx).sort((a, b) => a[1].localeCompare(b[1])).slice(0, 6);
      today.innerHTML = rows.length
        ? rows.map(classRow).join('')
        : '<div class="empty">No classes listed for today. <a href="timetable.html">See the full timetable</a>.</div>';
      const heading = $('#home-today-day');
      if (heading) heading.textContent = D.days[dayIdx];
    }

    const open = $('#hero-open');
    if (open) {
      open.innerHTML = D.centres.map(c => {
        const st = openState(c);
        return '<li><a href="centres.html#' + c.id + '">' +
          '<span class="dot" style="color:' + (st.open ? 'var(--lime-600)' : 'rgba(255,255,255,.35)') + '"></span>' +
          '<span>' + esc(c.name.replace(' Leisure Centre', '').replace('Canolfan Hamdden Huw Jones, ', '')) + '</span>' +
          '<em>' + esc(st.open ? st.text.replace('Open now · ', '') : (/Closed/.test(st.text) ? 'Closed' : st.text.replace('Today ', ''))) + '</em>' +
        '</a></li>';
      }).join('');
    }

    const price = $('#home-price');
    if (price) {
      const p = D.memberships.find(m => m.id === 'premium');
      price.textContent = '£' + p.monthly.toFixed(2);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Page: Centres                                                       */
  /* ------------------------------------------------------------------ */
  function renderCentres() {
    const grid = $('#centres-grid');
    if (!grid) return;

    function draw() {
      const q = ($('#centre-search').value || '').toLowerCase().trim();
      const onlyPool = $('#filter-pool').getAttribute('aria-pressed') === 'true';
      const onlyOpen = $('#filter-open').getAttribute('aria-pressed') === 'true';
      const facility = $('#filter-facility').value;

      const list = D.centres.filter(c => {
        if (onlyPool && !c.pool) return false;
        if (onlyOpen && !openState(c).open) return false;
        if (facility && !c.facilities.some(f => f.toLowerCase().includes(facility.toLowerCase()))) return false;
        if (q) {
          const hay = (c.name + ' ' + c.town + ' ' + c.address + ' ' + c.facilities.join(' ')).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      grid.innerHTML = list.length
        ? list.map(centreCard).join('')
        : '<div class="empty">No centres match those filters. <button class="btn btn--sm btn--ghost" type="button" id="reset-centres">Clear filters</button></div>';
      $('#centres-count').textContent = list.length + (list.length === 1 ? ' centre' : ' centres');
      const reset = $('#reset-centres');
      if (reset) reset.addEventListener('click', clearAll);
    }

    function clearAll() {
      $('#centre-search').value = '';
      $('#filter-facility').value = '';
      $('#filter-pool').setAttribute('aria-pressed', 'false');
      $('#filter-open').setAttribute('aria-pressed', 'false');
      draw();
    }

    // Populate facility filter from the data
    const facilities = Array.from(new Set(D.centres.flatMap(c => c.facilities))).sort();
    $('#filter-facility').insertAdjacentHTML('beforeend',
      facilities.map(f => '<option value="' + esc(f) + '">' + esc(f) + '</option>').join(''));

    $('#centre-search').addEventListener('input', draw);
    $('#filter-facility').addEventListener('change', draw);
    ['#filter-pool', '#filter-open'].forEach(sel => {
      $(sel).addEventListener('click', function () {
        this.setAttribute('aria-pressed', this.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
        draw();
      });
    });

    draw();
  }

  /* ------------------------------------------------------------------ */
  /* Page: Attractions                                                   */
  /* ------------------------------------------------------------------ */
  function renderAttractions() {
    const grid = $('#attractions-grid');
    if (!grid) return;
    grid.innerHTML = D.attractions.map(a =>
      '<article class="card" id="' + a.id + '">' +
        '<div class="card__media card__media--' + a.accent + '">' + esc(a.name) + '</div>' +
        '<div class="tag-row">' + a.tags.map(t => '<span class="tag tag--brand">' + esc(t) + '</span>').join('') + '</div>' +
        '<h3>' + esc(a.name) + '</h3>' +
        '<p>' + esc(a.blurb) + '</p>' +
        '<div class="centre__meta"><div>' + icon('pin') + '<span>' + esc(a.address) + '</span></div></div>' +
        (a.note ? '<div class="note note--warn">' + icon('info') + '<div>' + esc(a.note) + '</div></div>' : '') +
      '</article>').join('');
  }

  /* ------------------------------------------------------------------ */
  /* Page: Memberships                                                   */
  /* ------------------------------------------------------------------ */
  function renderMemberships() {
    const grid = $('#plans');
    if (!grid) return;
    let mode = 'monthly'; // monthly | concession

    function priceBlock(m) {
      if (m.poa) return '<div class="price"><b class="poa">Price on request</b></div>' +
        '<p class="small muted mb-0">Confirmed at your centre — call or pop in and we will talk you through it.</p>';
      const value = mode === 'concession' ? (m.concession != null ? m.concession : m.monthly) : m.monthly;
      const note = mode === 'concession' && m.concession == null ? 'No concession rate on this plan' : 'per month, direct debit';
      return '<div class="price"><b>£' + value.toFixed(2) + '</b><span>' + esc(note) + '</span></div>' +
        (m.annual ? '<p class="small muted mb-0">or £' + m.annual + ' paid annually</p>' : '');
    }

    function draw() {
      grid.innerHTML = D.memberships.map(m =>
        '<article class="card price-card' + (m.featured ? ' price-card--featured' : '') + '" id="' + m.id + '">' +
          (m.featured ? '<span class="price-card__flag">Most popular</span>' : '') +
          '<h3>' + esc(m.name) + '</h3>' +
          '<p class="small muted mb-0">' + esc(m.tagline) + '</p>' +
          priceBlock(m) +
          '<ul class="tick-list">' +
            m.includes.map(i => '<li>' + esc(i) + '</li>').join('') +
            m.excludes.map(i => '<li class="no">' + esc(i) + '</li>').join('') +
          '</ul>' +
          '<p class="small mb-0" style="margin-top:.7rem"><strong>Best for:</strong> ' + esc(m.best) + '</p>' +
          '<div class="card__foot">' +
            '<a class="btn btn--sm' + (m.featured ? ' btn--accent' : '') + '" href="#join">Join ' + esc(m.name) + '</a>' +
          '</div>' +
        '</article>').join('');
    }

    $$('#price-mode button').forEach(b => b.addEventListener('click', function () {
      $$('#price-mode button').forEach(x => x.setAttribute('aria-pressed', 'false'));
      this.setAttribute('aria-pressed', 'true');
      mode = this.dataset.mode;
      draw();
    }));

    draw();

    // Comparison table
    const table = $('#compare-body');
    if (table) {
      const features = ['Gym at every centre', 'All group exercise classes', 'Club Cycle studio sessions', 'Swimming at all pools', 'BOX12 boxing studio', 'Studio X small-group training'];
      const plans = D.memberships.filter(m => !m.poa);
      $('#compare-head').innerHTML = '<tr><th>Included</th>' + plans.map(p => '<th>' + esc(p.name) + '</th>').join('') + '</tr>';
      table.innerHTML = features.map(f =>
        '<tr><td>' + esc(f) + '</td>' + plans.map(p => {
          const yes = p.includes.some(i => i.toLowerCase().includes(f.toLowerCase().split(' ')[0]));
          return '<td>' + (yes ? '<span class="tag tag--lime">Yes</span>' : '<span class="tag">—</span>') + '</td>';
        }).join('') + '</tr>').join('');
    }
  }

  /* ------------------------------------------------------------------ */
  /* Page: Timetable                                                     */
  /* ------------------------------------------------------------------ */
  function renderTimetable() {
    const out = $('#tt-results');
    if (!out) return;

    const params = new URLSearchParams(location.search);
    let dayFilter = String((new Date().getDay() + 6) % 7);

    // Centre select
    $('#tt-centre').insertAdjacentHTML('beforeend',
      D.centres.map(c => '<option value="' + c.id + '">' + esc(c.name) + '</option>').join(''));
    if (params.get('centre')) $('#tt-centre').value = params.get('centre');

    // Class select
    const names = Object.keys(D.classTypes).sort();
    $('#tt-class').insertAdjacentHTML('beforeend',
      names.map(n => '<option value="' + esc(n) + '">' + esc(n) + '</option>').join(''));

    // Day chips
    $('#tt-days').innerHTML =
      '<button class="chip" type="button" data-day="all" aria-pressed="false">Whole week</button>' +
      D.days.map((d, i) =>
        '<button class="chip" type="button" data-day="' + i + '" aria-pressed="' + (String(i) === dayFilter) + '">' +
        esc(d.slice(0, 3)) + '</button>').join('');

    $$('#tt-days .chip').forEach(b => b.addEventListener('click', function () {
      $$('#tt-days .chip').forEach(x => x.setAttribute('aria-pressed', 'false'));
      this.setAttribute('aria-pressed', 'true');
      dayFilter = this.dataset.day;
      draw();
    }));

    function draw() {
      const centre = $('#tt-centre').value;
      const klass = $('#tt-class').value;
      const q = ($('#tt-search').value || '').toLowerCase().trim();
      const instructor = params.get('instructor');

      let rows = D.timetable.filter(r => {
        if (dayFilter !== 'all' && String(r[0]) !== dayFilter) return false;
        if (centre && r[4] !== centre) return false;
        if (klass && r[3] !== klass) return false;
        if (instructor && r[7] !== instructor) return false;
        if (q) {
          const c = D.centreById[r[4]];
          const hay = (r[3] + ' ' + r[5] + ' ' + (c ? c.name + ' ' + c.town : '')).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      rows.sort((a, b) => a[0] - b[0] || a[1].localeCompare(b[1]));

      if (!rows.length) {
        out.innerHTML = '<div class="empty">No classes match. Try another day or clear a filter.</div>';
      } else if (dayFilter === 'all') {
        let html = '';
        D.days.forEach((d, i) => {
          const dayRows = rows.filter(r => r[0] === i);
          if (!dayRows.length) return;
          html += '<h2 class="tt-day">' + esc(d) + '</h2>' + dayRows.map(classRow).join('');
        });
        out.innerHTML = html;
      } else {
        out.innerHTML = '<h2 class="tt-day">' + esc(D.days[+dayFilter]) + '</h2>' + rows.map(classRow).join('');
      }
      $('#tt-count').textContent = rows.length + (rows.length === 1 ? ' class' : ' classes');
    }

    ['#tt-centre', '#tt-class'].forEach(s => $(s).addEventListener('change', draw));
    $('#tt-search').addEventListener('input', draw);
    $('#tt-reset').addEventListener('click', () => {
      $('#tt-centre').value = ''; $('#tt-class').value = ''; $('#tt-search').value = '';
      history.replaceState(null, '', location.pathname);
      params.delete('instructor');
      draw();
    });

    draw();
  }

  /* ------------------------------------------------------------------ */
  /* Page: Instructors                                                   */
  /* ------------------------------------------------------------------ */
  function renderInstructors() {
    const out = $('#team-out');
    if (!out) return;

    const params = new URLSearchParams(location.search);

    $('#in-centre').insertAdjacentHTML('beforeend',
      D.centres.map(c => '<option value="' + c.id + '">' + esc(c.name) + '</option>').join(''));
    if (params.get('centre')) $('#in-centre').value = params.get('centre');

    $('#in-type').insertAdjacentHTML('beforeend',
      D.instructorTypes.map(t => '<option value="' + t.id + '">' + esc(t.label) + '</option>').join(''));

    function draw() {
      const centre = $('#in-centre').value;
      const type = $('#in-type').value;
      const q = ($('#in-search').value || '').toLowerCase().trim();
      const onlyNamed = $('#in-named').checked;

      const list = D.instructors.filter(p => {
        if (centre && p.centre !== centre) return false;
        if (type && p.type !== type) return false;
        if (onlyNamed && !p.name) return false;
        if (q) {
          const c = D.centreById[p.centre];
          const hay = (p.name + ' ' + p.role + ' ' + p.specialisms.join(' ') + ' ' + (c ? c.name + ' ' + c.town : '')).toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      if (!list.length) {
        out.innerHTML = '<div class="empty">No instructor spaces match those filters.</div>';
      } else if (centre) {
        out.innerHTML = groupBlock(D.centreById[centre], list);
      } else {
        out.innerHTML = D.centres.map(c => {
          const members = list.filter(p => p.centre === c.id);
          return members.length ? groupBlock(c, members) : '';
        }).join('');
      }

      const filled = list.filter(p => p.name).length;
      $('#in-count').textContent = list.length + ' instructor ' + (list.length === 1 ? 'space' : 'spaces') +
        ' · ' + filled + ' profile' + (filled === 1 ? '' : 's') + ' published';

      $$('[data-enquire]', out).forEach(b => b.addEventListener('click', () => enquire(b.dataset.enquire)));
    }

    function groupBlock(c, members) {
      return '<div class="team-centre-head" id="' + c.id + '">' +
          '<h2>' + esc(c.name) + '</h2>' +
          '<span class="tag tag--brand">' + members.length + ' spaces</span>' +
        '</div>' +
        '<div class="team-grid">' + members.map(personCard).join('') + '</div>';
    }

    function enquire(id) {
      const p = D.instructors.find(x => x.id === id);
      if (!p) return;
      const c = D.centreById[p.centre];
      const subject = encodeURIComponent((p.type === 'pt' ? 'Personal training enquiry' : 'Instructor enquiry') + ' — ' + p.role + ' at ' + c.name);
      openEnquiry(p.name || p.role,
        '<p class="mb-0"><strong>' + esc(p.role) + '</strong> · ' + esc(c.name) + '</p>' +
        '<div class="tag-row" style="margin:.75rem 0">' + p.specialisms.map(s => '<span class="tag">' + esc(s) + '</span>').join('') + '</div>' +
        (p.bio ? '<p>' + esc(p.bio) + '</p>' : '<p class="muted small">This profile is not published yet — the centre team will put you in touch with the right instructor.</p>') +
        '<div class="btn-row" style="margin-top:1rem">' +
          '<a class="btn btn--sm" href="mailto:' + esc(p.email || c.email) + '?subject=' + subject + '">Email the centre</a>' +
          '<a class="btn btn--sm btn--ghost" href="' + telHref(p.phone || c.phone) + '">' + esc(p.phone || c.phone) + '</a>' +
        '</div>');
    }

    ['#in-centre', '#in-type'].forEach(s => $(s).addEventListener('change', draw));
    $('#in-search').addEventListener('input', draw);
    $('#in-named').addEventListener('change', draw);
    $('#in-reset').addEventListener('click', () => {
      $('#in-centre').value = ''; $('#in-type').value = ''; $('#in-search').value = '';
      $('#in-named').checked = false;
      draw();
    });

    // Headline stats
    $('#in-total').textContent = D.instructors.length;
    $('#in-centres-total').textContent = D.centres.length;

    draw();
  }

  /* ------------------------------------------------------------------ */
  /* Page: Swimming                                                      */
  /* ------------------------------------------------------------------ */
  function renderSwimming() {
    const stages = $('#swim-stages');
    if (stages) {
      stages.innerHTML = D.swimStages.map((s, i) =>
        '<article class="card">' +
          '<div class="card__icon">' + icon('swim') + '</div>' +
          '<div class="tag-row"><span class="tag tag--brand">' + esc(s.age) + '</span></div>' +
          '<h3>' + esc(s.name) + '</h3>' +
          '<p>' + esc(s.desc) + '</p>' +
        '</article>').join('');
    }
    const sessions = $('#swim-sessions');
    if (sessions) {
      sessions.innerHTML = D.swimSessions.map(s =>
        '<article class="card"><h3>' + esc(s.name) + '</h3><p>' + esc(s.desc) + '</p></article>').join('');
    }
    const pools = $('#swim-pools');
    if (pools) {
      pools.innerHTML = D.centres.filter(c => c.pool).map(centreCard).join('');
    }
    const aqua = $('#swim-aqua');
    if (aqua) {
      const rows = D.timetable.filter(r => (D.classTypes[r[3]] || {}).cat === 'aqua')
        .sort((a, b) => a[0] - b[0] || a[1].localeCompare(b[1]));
      let html = '';
      D.days.forEach((d, i) => {
        const dayRows = rows.filter(r => r[0] === i);
        if (!dayRows.length) return;
        html += '<h3 class="tt-day">' + esc(d) + '</h3>' + dayRows.map(classRow).join('');
      });
      aqua.innerHTML = html || '<div class="empty">No aqua classes listed.</div>';
    }
  }

  /* ------------------------------------------------------------------ */
  /* Page: Contact                                                       */
  /* ------------------------------------------------------------------ */
  function renderContact() {
    const list = $('#contact-list');
    if (list) {
      list.innerHTML = D.centres.map(c =>
        '<tr>' +
          '<td><strong>' + esc(c.name) + '</strong><div class="small muted">' + esc(c.address) + '</div></td>' +
          '<td class="num"><a href="' + telHref(c.phone) + '">' + esc(c.phone) + '</a></td>' +
          '<td><a href="mailto:' + esc(c.email) + '">' + esc(c.email) + '</a></td>' +
          '<td><a class="btn btn--sm btn--ghost" href="' + c.map + '" target="_blank" rel="noopener">Map</a></td>' +
        '</tr>').join('');
    }

    const faqs = $('#faq-list');
    if (faqs) {
      faqs.innerHTML = D.faqs.map(f =>
        '<details class="acc"><summary>' + esc(f.q) + '</summary><div class="acc__body"><p>' + esc(f.a) + '</p></div></details>').join('');
    }

    const sel = $('#form-centre');
    if (sel) {
      sel.insertAdjacentHTML('beforeend',
        D.centres.map(c => '<option value="' + esc(c.name) + '">' + esc(c.name) + '</option>').join(''));
    }

    const form = $('#contact-form');
    if (form) {
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        const data = new FormData(form);
        const centre = data.get('centre');
        const target = D.centres.find(c => c.name === centre);
        const to = target ? target.email : 'enquiries@denbighshireleisure.co.uk';
        const subject = encodeURIComponent('Website enquiry: ' + (data.get('topic') || 'General'));
        const body = encodeURIComponent(
          'Name: ' + data.get('name') + '\n' +
          'Email: ' + data.get('email') + '\n' +
          'Phone: ' + (data.get('phone') || '—') + '\n' +
          'Centre: ' + (centre || '—') + '\n\n' +
          data.get('message'));
        window.location.href = 'mailto:' + to + '?subject=' + subject + '&body=' + body;
        $('#form-status').hidden = false;
      });
    }
  }

  /* ------------------------------------------------------------------ */
  /* Alert bar                                                           */
  /* ------------------------------------------------------------------ */
  function initAlertBar() {
    const bar = $('#alert-bar');
    if (!bar) return;
    if (sessionStorage.getItem('dll-alert-dismissed') === '1') { bar.hidden = true; return; }
    const close = $('.alert-bar__close', bar);
    if (close) close.addEventListener('click', () => {
      bar.hidden = true;
      sessionStorage.setItem('dll-alert-dismissed', '1');
    });
  }

  /* ------------------------------------------------------------------ */
  /* Boot                                                                */
  /* ------------------------------------------------------------------ */
  function boot() {
    Theme.init();
    renderHeader();
    Theme.apply(document.documentElement.dataset.theme || 'light'); // paint the toggle icon
    renderFooter();
    initAlertBar();

    const routes = {
      home: renderHome,
      centres: renderCentres,
      attractions: renderAttractions,
      memberships: renderMemberships,
      timetable: renderTimetable,
      instructors: renderInstructors,
      swimming: renderSwimming,
      contact: renderContact
    };
    $$('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });

    if (routes[page]) {
      try { routes[page](); }
      catch (err) { console.error('Page render failed:', err); }
    }

    Lang.init(); // after render so injected chrome is translated too

    // Smooth anchor focus for accessibility
    $$('a[href^="#"]').forEach(a => a.addEventListener('click', () => {
      const t = document.getElementById(a.getAttribute('href').slice(1));
      if (t) { t.setAttribute('tabindex', '-1'); setTimeout(() => t.focus({ preventScroll: true }), 300); }
    }));
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
