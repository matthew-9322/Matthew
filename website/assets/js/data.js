/* =========================================================================
   Denbighshire Leisure — site data
   -------------------------------------------------------------------------
   Everything the site renders comes from this one file. Update the arrays
   below and every page (centres, timetable, instructors, memberships)
   updates with it. No build step, no CMS required.
   ========================================================================= */

window.DLL = (function () {
  'use strict';

  /* ---------------------------------------------------------------------
     1. CENTRES
     `hours` are indicative and each card tells visitors to confirm with the
     centre — replace with the live reception hours when you have them.
     --------------------------------------------------------------------- */
  const centres = [
    {
      id: 'rhyl',
      name: 'Rhyl Leisure Centre',
      nameCy: 'Canolfan Hamdden y Rhyl',
      town: 'Rhyl',
      address: 'Grange Road, Rhyl, LL18 4BY',
      phone: '01824 712661',
      email: 'rhylleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Rhyl+Leisure+Centre+Grange+Road+Rhyl+LL18+4BY',
      blurb: 'Our largest coastal centre — a 25m pool, a big fitness suite, sports halls and the North Wales Bowls Centre all under one roof.',
      accent: 'b',
      pool: true,
      facilities: ['25m swimming pool', 'Learner pool', 'Fitness suite', 'Group exercise studio', 'Studio cycling', 'Sports hall', '6-a-side football', 'Indoor bowls', 'Café'],
      hours: [
        ['Monday – Friday', '06:30 – 22:00'],
        ['Saturday', '08:00 – 18:00'],
        ['Sunday', '08:00 – 20:00']
      ],
      access: ['Step-free entry', 'Accessible changing places', 'Pool hoist', 'Blue badge parking', 'Induction loop at reception']
    },
    {
      id: 'prestatyn',
      name: 'Prestatyn Leisure Centre',
      nameCy: 'Canolfan Hamdden Prestatyn',
      town: 'Prestatyn',
      address: '2 Princes Avenue, Prestatyn, LL19 8RS',
      phone: '01824 712662',
      email: 'prestatynleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Prestatyn+Leisure+Centre+Princes+Avenue+Prestatyn+LL19+8RS',
      blurb: 'Fitness suite, sports halls, a climbing wall and floodlit outdoor pitches, shared with Prestatyn High School. Swimming is a short hop away at Nova.',
      accent: 'a',
      pool: false,
      facilities: ['Fitness suite', 'Group exercise studio', 'Sports hall', 'Climbing wall', '3G floodlit pitches', 'Squash courts'],
      hours: [
        ['Monday – Friday', '07:00 – 22:00'],
        ['Saturday', '09:00 – 17:00'],
        ['Sunday', '09:00 – 17:00']
      ],
      access: ['Step-free entry', 'Accessible WC', 'Blue badge parking']
    },
    {
      id: 'stasaph',
      name: 'St Asaph Leisure Centre',
      nameCy: 'Canolfan Hamdden Llanelwy',
      town: 'St Asaph',
      address: 'Upper Denbigh Road, St Asaph, LL17 0RL',
      phone: '01824 712663',
      email: 'stasaphleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=St+Asaph+Leisure+Centre+Upper+Denbigh+Road+LL17+0RL',
      blurb: 'A friendly community centre with a well-equipped gym, a busy class studio and courts for everything from badminton to netball.',
      accent: 'c',
      pool: false,
      facilities: ['Fitness suite', 'Group exercise studio', 'Sports hall', 'Badminton & netball courts', '3G floodlit pitch'],
      hours: [
        ['Monday – Friday', '07:00 – 21:30'],
        ['Saturday', '09:00 – 16:00'],
        ['Sunday', '09:00 – 16:00']
      ],
      access: ['Step-free entry', 'Accessible WC', 'Blue badge parking']
    },
    {
      id: 'denbigh',
      name: 'Denbigh Leisure Centre',
      nameCy: 'Canolfan Hamdden Dinbych',
      town: 'Denbigh',
      address: 'Ruthin Road, Denbigh, LL16 3HB',
      phone: '01824 712664',
      email: 'denbighleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Denbigh+Leisure+Centre+Ruthin+Road+Denbigh+LL16+3HB',
      blurb: 'Pool, gym and studio in the heart of the Vale — with swimming lessons running right through the week.',
      accent: 'b',
      pool: true,
      facilities: ['Swimming pool', 'Fitness suite', 'Group exercise studio', 'Sports hall', 'Squash courts', 'Outdoor pitches'],
      hours: [
        ['Monday – Friday', '06:30 – 21:30'],
        ['Saturday', '08:30 – 17:00'],
        ['Sunday', '08:30 – 17:00']
      ],
      access: ['Step-free entry', 'Pool hoist', 'Accessible changing', 'Blue badge parking']
    },
    {
      id: 'ruthin',
      name: 'Ruthin Leisure Centre',
      nameCy: 'Canolfan Hamdden Rhuthun',
      town: 'Ruthin',
      address: 'Mold Road, Ruthin, LL15 1EG',
      phone: '01824 712665',
      email: 'ruthinleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Ruthin+Leisure+Centre+Mold+Road+Ruthin+LL15+1EG',
      blurb: 'Swim, train and play in Ruthin — pool, fitness suite, studio and a full sports hall programme.',
      accent: 'c',
      pool: true,
      facilities: ['Swimming pool', 'Fitness suite', 'Group exercise studio', 'Sports hall', 'Squash courts', 'Outdoor pitches'],
      hours: [
        ['Monday – Friday', '06:30 – 21:30'],
        ['Saturday', '08:30 – 17:00'],
        ['Sunday', '08:30 – 17:00']
      ],
      access: ['Step-free entry', 'Pool hoist', 'Accessible changing', 'Blue badge parking']
    },
    {
      id: 'corwen',
      name: 'Canolfan Hamdden Huw Jones, Corwen',
      nameCy: 'Canolfan Hamdden Huw Jones, Corwen',
      town: 'Corwen',
      address: 'Carrog Road, Corwen, LL21 9RW',
      phone: '01824 712666',
      email: 'corwenleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Canolfan+Hamdden+Huw+Jones+Corwen+LL21+9RW',
      blurb: 'A warm welcome in the Dee Valley — pool, gym and hall serving Corwen, Carrog and the surrounding villages.',
      accent: 'd',
      pool: true,
      facilities: ['Swimming pool', 'Fitness suite', 'Group exercise studio', 'Sports hall'],
      hours: [
        ['Monday – Friday', '07:00 – 21:00'],
        ['Saturday', '09:00 – 15:00'],
        ['Sunday', 'Closed']
      ],
      access: ['Step-free entry', 'Pool hoist', 'Accessible WC', 'Free parking']
    },
    {
      id: 'llangollen',
      name: 'Llangollen Leisure Centre',
      nameCy: 'Canolfan Hamdden Llangollen',
      town: 'Llangollen',
      address: 'Dinbren Road, Llangollen, LL20 8TG',
      phone: '01824 712667',
      email: 'llangollenleisurecentre@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Llangollen+Leisure+Centre+Dinbren+Road+Llangollen+LL20+8TG',
      blurb: 'Gym, studio and sports hall alongside Ysgol Dinas Brân, with classes most evenings.',
      accent: 'd',
      pool: false,
      facilities: ['Fitness suite', 'Group exercise studio', 'Sports hall', 'Outdoor pitches'],
      hours: [
        ['Monday – Friday', '16:00 – 21:30'],
        ['Saturday', '09:00 – 13:00'],
        ['Sunday', 'Closed']
      ],
      access: ['Step-free entry', 'Accessible WC', 'Free parking']
    },
    {
      id: 'nova',
      name: 'Nova Prestatyn',
      nameCy: 'Nova Prestatyn',
      town: 'Prestatyn',
      address: 'Central Beach, Prestatyn, LL19 7EY',
      phone: '01824 712662',
      email: 'nova@denbighshireleisure.co.uk',
      map: 'https://www.google.com/maps/search/?api=1&query=Nova+Prestatyn+Central+Beach+LL19+7EY',
      blurb: 'Seafront swimming, a three-storey pirate soft play and a venue space — one of North East Wales’ biggest indoor attractions.',
      accent: 'a',
      pool: true,
      facilities: ['4-lane swimming pool', 'Splash pool', 'Soft play', 'Fitness suite', 'Venue & theatre space', 'Café & bar'],
      hours: [
        ['Monday – Friday', '09:00 – 21:00'],
        ['Saturday', '09:00 – 18:00'],
        ['Sunday', '09:00 – 18:00']
      ],
      access: ['Step-free entry', 'Pool hoist', 'Changing Places facility', 'Beachfront parking']
    }
  ];

  /* ---------------------------------------------------------------------
     2. ATTRACTIONS & VENUES
     --------------------------------------------------------------------- */
  const attractions = [
    {
      id: 'sc2',
      name: 'SC2',
      town: 'Rhyl',
      address: 'West Parade, Rhyl',
      accent: 'a',
      tags: ['Waterpark', 'Family', 'Splash pad'],
      blurb: 'An indoor waterpark on Rhyl’s seafront with flumes, a wave feature and an outdoor splash pad for the summer — plus Ninja TAG and adventure play in the same building.',
      note: 'Parts of SC2 may be closed for maintenance. Please check before travelling.'
    },
    {
      id: 'ninjatag',
      name: 'Ninja TAG',
      town: 'Rhyl',
      address: 'At SC2, West Parade, Rhyl',
      accent: 'd',
      tags: ['Adventure', 'Age 5+', 'Groups'],
      blurb: 'A multi-level indoor assault course somewhere between Total Wipeout and Ninja Warrior. Take on the Sea of Rope, the Quarter Pipe and the Spider Wall.'
    },
    {
      id: 'novaattraction',
      name: 'Nova Prestatyn',
      town: 'Prestatyn',
      address: 'Central Beach, Prestatyn',
      accent: 'b',
      tags: ['Swimming', 'Soft play', 'Seafront'],
      blurb: 'A four-lane pool and splash pool, a three-storey pirate-themed soft play, a café and a venue space — right on the beach.'
    },
    {
      id: 'pavilion',
      name: 'Rhyl Pavilion Theatre',
      town: 'Rhyl',
      address: 'East Parade, Rhyl',
      accent: 'e',
      tags: ['1,031 seats', 'Live shows', 'Panto'],
      blurb: 'A 1,031-seat waterfront theatre built to take everything from touring musicals and comedy to tribute nights and the Christmas panto.'
    },
    {
      id: '1891',
      name: '1891 Restaurant & Bar',
      town: 'Rhyl',
      address: 'Rhyl Pavilion Theatre, East Parade, Rhyl',
      accent: 'c',
      tags: ['Dining', 'Pre-show', 'Sea views'],
      blurb: 'Contemporary dining above the theatre with views along the North Wales coast towards Eryri. Named after the year the Pavilion first opened.'
    },
    {
      id: 'bowls',
      name: 'North Wales Bowls Centre',
      town: 'Rhyl',
      address: 'Grange Road, Rhyl',
      accent: 'c',
      tags: ['Indoor bowls', 'Clubs', 'Competitions'],
      blurb: 'A dedicated indoor bowls centre hosting club sessions, coaching, roll-ups and national competition play all year round.'
    },
    {
      id: 'craft',
      name: 'Ruthin Craft Centre & Caffi R',
      town: 'Ruthin',
      address: 'Park Road, Ruthin',
      accent: 'd',
      tags: ['Galleries', 'Workshops', 'Café'],
      blurb: 'The Centre for the Applied Arts — free galleries, artist studios, a craft shop and a café at the heart of Ruthin.'
    },
    {
      id: 'halls',
      name: 'Town halls & Llangollen Pavilion',
      town: 'Countywide',
      address: 'Rhyl, Denbigh & Llangollen',
      accent: 'b',
      tags: ['Venue hire', 'Events', 'Weddings'],
      blurb: 'Rhyl Town Hall, Denbigh Town Hall and Llangollen Pavilion are available for conferences, weddings, community events and large-scale performance.'
    }
  ];

  /* ---------------------------------------------------------------------
     3. MEMBERSHIPS
     Prices are monthly direct debit. `annual` is the up-front yearly price
     (set to null where you don't offer one). `poa: true` hides the number.
     --------------------------------------------------------------------- */
  const joiningFee = 25;

  const memberships = [
    {
      id: 'premium-plus',
      name: 'Premium Plus',
      tagline: 'Everything we do, everywhere we do it.',
      monthly: 49.00,
      concession: 44.00,
      annual: 539,
      featured: true,
      includes: ['Gym at every centre', 'All group exercise classes', 'Club Cycle studio sessions', 'Swimming at all pools', 'BOX12 boxing studio', 'Studio X small-group training'],
      excludes: [],
      best: 'You want the lot — including BOX12 and Studio X.'
    },
    {
      id: 'premium',
      name: 'Premium',
      tagline: 'Gym, swim and classes across the county.',
      monthly: 42.00,
      concession: 37.00,
      annual: 462,
      includes: ['Gym at every centre', 'All group exercise classes', 'Club Cycle studio sessions', 'Swimming at all pools'],
      excludes: ['BOX12 boxing studio', 'Studio X small-group training'],
      best: 'Most people. Train anywhere, swim anywhere, book any class.'
    },
    {
      id: 'premium-plus-joint',
      name: 'Premium Plus Joint',
      tagline: 'Two people, one direct debit.',
      monthly: 98.00,
      concession: null,
      annual: null,
      includes: ['Everything in Premium Plus, for two people', 'Weekend racket sports included', 'One shared direct debit'],
      excludes: [],
      best: 'Couples and housemates who train together.'
    },
    {
      id: 'core-gym',
      name: 'Core Gym',
      tagline: 'Straightforward gym access.',
      poa: true,
      includes: ['Gym at every centre', 'Free induction and programme'],
      excludes: ['Group exercise classes', 'Swimming', 'Club Cycle'],
      best: 'Gym-only trainers who don’t need classes or swim.'
    },
    {
      id: 'over60',
      name: 'Over 60s Premium Off-Peak',
      tagline: 'Quieter times, gentler price.',
      poa: true,
      includes: ['Gym, swim and classes off-peak', 'Access to over-60s sessions', 'Free tea or coffee after your session'],
      excludes: ['Peak-time access'],
      best: 'Over-60s who can train during the day.'
    },
    {
      id: 'junior',
      name: 'Junior & Student',
      tagline: 'For 11–17s and full-time students.',
      poa: true,
      includes: ['Supervised gym access (age appropriate)', 'Junior classes and swim', 'Holiday activity discounts'],
      excludes: [],
      best: 'Young people building a training habit.'
    }
  ];

  /* ---------------------------------------------------------------------
     4. INSTRUCTOR SPACES
     -------------------------------------------------------------------------
     Every instructor position at every centre has a reserved space here.
     To publish a profile, fill in the fields on that slot:

       name:   'Full name'
       photo:  'assets/img/team/filename.jpg'   (4:3 works best)
       bio:    'One or two sentences.'
       quals:  ['Level 3 Personal Trainer', 'First aid']
       teaches:['Studio Cycling', 'Body Conditioning']
       email / phone: optional direct contact

     Leave `name` empty and the space renders as a clearly-marked
     "profile coming soon" card — the position still shows on the site so
     members can see who covers what, and nothing has to be invented.
     --------------------------------------------------------------------- */

  // Role templates used to build the roster for each centre.
  const ROLES = {
    manager:   { role: 'Fitness & Wellbeing Manager', type: 'gym',       specialisms: ['Programme design', 'Team leadership'] },
    senior:    { role: 'Senior Gym Instructor',       type: 'gym',       specialisms: ['Inductions', 'Strength training'] },
    gym:       { role: 'Gym Instructor',              type: 'gym',       specialisms: ['Inductions', 'Programme reviews'] },
    pt:        { role: 'Personal Trainer',            type: 'pt',        specialisms: ['1-2-1 coaching', 'Fat loss & strength'] },
    ptStrength:{ role: 'Personal Trainer',            type: 'pt',        specialisms: ['Strength & conditioning', 'Olympic lifting'] },
    box12:     { role: 'BOX12 Coach',                 type: 'classes',   specialisms: ['BOX12', 'Boxing technique'] },
    studiox:   { role: 'Studio X Coach',              type: 'classes',   specialisms: ['Studio X', 'Small-group training'] },
    cycle:     { role: 'Studio Cycling Instructor',   type: 'classes',   specialisms: ['Club Cycle', 'Vibe'] },
    group:     { role: 'Group Exercise Instructor',   type: 'classes',   specialisms: ['Body conditioning', 'Step & tone'] },
    yoga:      { role: 'Yoga & Pilates Instructor',   type: 'classes',   specialisms: ['Yoga', 'Pilates', 'Mobility'] },
    aqua:      { role: 'Aqua Instructor',             type: 'aqua',      specialisms: ['Aqua aerobics', 'Aqua circuits'] },
    swim:      { role: 'Swimming Teacher',            type: 'aqua',      specialisms: ['Swim Wales Learn to Swim', 'Adult lessons'] },
    swimSenior:{ role: 'Senior Swimming Teacher',     type: 'aqua',      specialisms: ['Learn to Swim lead', 'Teacher mentoring'] },
    referral:  { role: 'Exercise Referral Instructor',type: 'wellbeing', specialisms: ['National Exercise Referral Scheme', 'Long-term conditions'] },
    older:     { role: 'Older Adults Instructor',     type: 'wellbeing', specialisms: ['Strength & balance', 'Falls prevention'] },
    junior:    { role: 'Junior Activity Coach',       type: 'wellbeing', specialisms: ['Junior gym', 'Holiday camps'] }
  };

  // Which positions each centre runs. Add or remove entries freely —
  // the instructors page rebuilds itself from this map.
  const ROSTER = {
    rhyl:       ['manager', 'senior', 'gym', 'gym', 'gym', 'pt', 'ptStrength', 'box12', 'studiox', 'cycle', 'group', 'group', 'yoga', 'aqua', 'swimSenior', 'swim', 'swim', 'referral', 'older', 'junior'],
    prestatyn:  ['manager', 'senior', 'gym', 'gym', 'pt', 'box12', 'cycle', 'group', 'yoga', 'referral', 'older', 'junior'],
    stasaph:    ['senior', 'gym', 'gym', 'pt', 'cycle', 'group', 'yoga', 'referral', 'older'],
    denbigh:    ['manager', 'senior', 'gym', 'gym', 'pt', 'cycle', 'group', 'yoga', 'aqua', 'swimSenior', 'swim', 'swim', 'referral', 'older', 'junior'],
    ruthin:     ['manager', 'senior', 'gym', 'gym', 'pt', 'cycle', 'group', 'yoga', 'aqua', 'swimSenior', 'swim', 'referral', 'older', 'junior'],
    corwen:     ['senior', 'gym', 'pt', 'group', 'yoga', 'aqua', 'swim', 'older'],
    llangollen: ['senior', 'gym', 'pt', 'cycle', 'group', 'yoga', 'older'],
    nova:       ['senior', 'gym', 'pt', 'group', 'aqua', 'swimSenior', 'swim', 'swim', 'junior']
  };

  // Build the instructor spaces. Every entry below is a real, reserved
  // space on the site — ready for a name, photo and bio.
  const instructors = [];
  Object.keys(ROSTER).forEach(function (centreId) {
    const counts = {};
    ROSTER[centreId].forEach(function (key) {
      counts[key] = (counts[key] || 0) + 1;
      const tpl = ROLES[key];
      instructors.push({
        id: centreId + '-' + key + '-' + counts[key],
        centre: centreId,
        role: tpl.role,
        type: tpl.type,
        specialisms: tpl.specialisms.slice(),
        // --- fill these in to publish a profile ---
        name: '',
        photo: '',
        bio: '',
        quals: [],
        teaches: [],
        email: '',
        phone: ''
      });
    });
  });

  const instructorTypes = [
    { id: 'gym', label: 'Gym floor' },
    { id: 'pt', label: 'Personal training' },
    { id: 'classes', label: 'Group exercise' },
    { id: 'aqua', label: 'Swim & aqua' },
    { id: 'wellbeing', label: 'Health & wellbeing' }
  ];

  /* ---------------------------------------------------------------------
     5. CLASS TIMETABLE
     Compact format: [day, start, duration(min), class, centre, room, level, instructorSlotId]
     day: 0 = Monday … 6 = Sunday. Leave instructor as '' if unassigned.
     --------------------------------------------------------------------- */
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  const classTypes = {
    'Club Cycle': { cat: 'cardio', desc: 'Instructor-led studio cycling to music. Set your own resistance — everyone rides their own ride.' },
    'Vibe': { cat: 'cardio', desc: 'Studio cycling with the lights down and the music up. No experience needed.' },
    'BOX12': { cat: 'strength', desc: '12 stations, 12 rounds, bags and gloves. High-intensity boxing circuits.' },
    'Studio X': { cat: 'strength', desc: 'Small-group functional training — sleds, rigs and rowers, coached throughout.' },
    'Body Conditioning': { cat: 'strength', desc: 'Full-body toning with weights, bands and bodyweight work.' },
    'Step & Tone': { cat: 'cardio', desc: 'Classic step aerobics followed by a toning finish.' },
    'Circuits': { cat: 'cardio', desc: 'Timed stations mixing cardio and resistance. Work at your own pace.' },
    'Yoga': { cat: 'mind', desc: 'Breath, strength and flexibility. Mats provided.' },
    'Pilates': { cat: 'mind', desc: 'Core control, posture and mobility — low impact, high focus.' },
    'Aqua Aerobics': { cat: 'aqua', desc: 'A full workout in the pool with almost no impact on your joints.' },
    'Aqua Circuits': { cat: 'aqua', desc: 'Interval-style stations in the water. Non-swimmers welcome.' },
    'Strength & Balance': { cat: 'wellbeing', desc: 'Evidence-based falls-prevention work for older adults, seated options throughout.' },
    'Junior Gym': { cat: 'wellbeing', desc: 'Supervised gym session for 11–15s with a coach on the floor.' },
    'Legs, Bums & Tums': { cat: 'strength', desc: 'Lower body and core conditioning to music.' }
  };

  // day, time, mins, class, centre, room, level, instructor slot
  const timetable = [
    [0, '06:30', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [0, '09:30', 45, 'Aqua Aerobics', 'rhyl', 'Main Pool', 'All levels', 'rhyl-aqua-1'],
    [0, '10:30', 45, 'Strength & Balance', 'rhyl', 'Studio 2', 'Gentle', 'rhyl-older-1'],
    [0, '12:15', 30, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [0, '17:30', 45, 'Studio X', 'rhyl', 'Studio X', 'Intermediate', 'rhyl-studiox-1'],
    [0, '18:30', 60, 'Body Conditioning', 'rhyl', 'Studio 1', 'All levels', 'rhyl-group-1'],
    [0, '19:30', 60, 'Yoga', 'rhyl', 'Studio 2', 'All levels', 'rhyl-yoga-1'],
    [0, '09:15', 45, 'Circuits', 'prestatyn', 'Sports Hall', 'All levels', 'prestatyn-group-1'],
    [0, '18:00', 45, 'Club Cycle', 'prestatyn', 'Cycle Studio', 'All levels', 'prestatyn-cycle-1'],
    [0, '19:00', 60, 'Pilates', 'prestatyn', 'Studio', 'All levels', 'prestatyn-yoga-1'],
    [0, '18:00', 60, 'Body Conditioning', 'stasaph', 'Studio', 'All levels', 'stasaph-group-1'],
    [0, '19:15', 60, 'Yoga', 'stasaph', 'Studio', 'Beginner', 'stasaph-yoga-1'],
    [0, '10:00', 45, 'Aqua Aerobics', 'denbigh', 'Pool', 'All levels', 'denbigh-aqua-1'],
    [0, '18:15', 45, 'Club Cycle', 'denbigh', 'Cycle Studio', 'All levels', 'denbigh-cycle-1'],
    [0, '19:15', 60, 'Legs, Bums & Tums', 'denbigh', 'Studio', 'All levels', 'denbigh-group-1'],
    [0, '18:00', 60, 'Circuits', 'ruthin', 'Sports Hall', 'All levels', 'ruthin-group-1'],
    [0, '19:15', 60, 'Yoga', 'ruthin', 'Studio', 'All levels', 'ruthin-yoga-1'],
    [0, '18:30', 60, 'Body Conditioning', 'llangollen', 'Studio', 'All levels', 'llangollen-group-1'],
    [0, '19:00', 45, 'Aqua Aerobics', 'nova', 'Pool', 'All levels', 'nova-aqua-1'],

    [1, '06:30', 45, 'Studio X', 'rhyl', 'Studio X', 'Intermediate', 'rhyl-studiox-1'],
    [1, '09:30', 60, 'Pilates', 'rhyl', 'Studio 2', 'All levels', 'rhyl-yoga-1'],
    [1, '11:00', 45, 'Strength & Balance', 'denbigh', 'Studio', 'Gentle', 'denbigh-older-1'],
    [1, '12:15', 30, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [1, '17:45', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [1, '18:45', 60, 'Circuits', 'rhyl', 'Sports Hall', 'All levels', 'rhyl-group-2'],
    [1, '18:00', 60, 'Yoga', 'prestatyn', 'Studio', 'All levels', 'prestatyn-yoga-1'],
    [1, '19:15', 30, 'BOX12', 'prestatyn', 'BOX12 Studio', 'All levels', 'prestatyn-box12-1'],
    [1, '17:30', 45, 'Club Cycle', 'stasaph', 'Studio', 'All levels', 'stasaph-cycle-1'],
    [1, '18:30', 60, 'Body Conditioning', 'stasaph', 'Studio', 'All levels', 'stasaph-group-1'],
    [1, '18:00', 60, 'Pilates', 'denbigh', 'Studio', 'All levels', 'denbigh-yoga-1'],
    [1, '18:15', 45, 'Club Cycle', 'ruthin', 'Studio', 'All levels', 'ruthin-cycle-1'],
    [1, '19:15', 60, 'Body Conditioning', 'ruthin', 'Studio', 'All levels', 'ruthin-group-1'],
    [1, '18:30', 60, 'Yoga', 'llangollen', 'Studio', 'All levels', 'llangollen-yoga-1'],
    [1, '10:30', 45, 'Aqua Circuits', 'corwen', 'Pool', 'All levels', 'corwen-aqua-1'],
    [1, '18:00', 60, 'Body Conditioning', 'corwen', 'Studio', 'All levels', 'corwen-group-1'],

    [2, '06:30', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [2, '09:30', 45, 'Aqua Aerobics', 'rhyl', 'Main Pool', 'All levels', 'rhyl-aqua-1'],
    [2, '10:30', 45, 'Strength & Balance', 'rhyl', 'Studio 2', 'Gentle', 'rhyl-older-1'],
    [2, '17:30', 30, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [2, '18:15', 60, 'Step & Tone', 'rhyl', 'Studio 1', 'All levels', 'rhyl-group-1'],
    [2, '19:30', 60, 'Yoga', 'rhyl', 'Studio 2', 'All levels', 'rhyl-yoga-1'],
    [2, '09:15', 45, 'Circuits', 'prestatyn', 'Sports Hall', 'All levels', 'prestatyn-group-1'],
    [2, '18:00', 45, 'Club Cycle', 'prestatyn', 'Cycle Studio', 'All levels', 'prestatyn-cycle-1'],
    [2, '18:00', 60, 'Circuits', 'stasaph', 'Sports Hall', 'All levels', 'stasaph-group-1'],
    [2, '10:00', 45, 'Aqua Aerobics', 'denbigh', 'Pool', 'All levels', 'denbigh-aqua-1'],
    [2, '18:15', 60, 'Body Conditioning', 'denbigh', 'Studio', 'All levels', 'denbigh-group-1'],
    [2, '10:30', 45, 'Strength & Balance', 'ruthin', 'Studio', 'Gentle', 'ruthin-older-1'],
    [2, '18:00', 45, 'Aqua Circuits', 'ruthin', 'Pool', 'All levels', 'ruthin-aqua-1'],
    [2, '19:00', 60, 'Pilates', 'ruthin', 'Studio', 'All levels', 'ruthin-yoga-1'],
    [2, '18:30', 45, 'Club Cycle', 'llangollen', 'Studio', 'All levels', 'llangollen-cycle-1'],
    [2, '18:00', 45, 'Aqua Aerobics', 'nova', 'Pool', 'All levels', 'nova-aqua-1'],

    [3, '06:30', 45, 'Studio X', 'rhyl', 'Studio X', 'Intermediate', 'rhyl-studiox-1'],
    [3, '09:30', 60, 'Yoga', 'rhyl', 'Studio 2', 'Beginner', 'rhyl-yoga-1'],
    [3, '12:15', 30, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [3, '17:45', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [3, '18:45', 60, 'Body Conditioning', 'rhyl', 'Studio 1', 'All levels', 'rhyl-group-2'],
    [3, '11:00', 45, 'Strength & Balance', 'prestatyn', 'Studio', 'Gentle', 'prestatyn-older-1'],
    [3, '18:00', 60, 'Body Conditioning', 'prestatyn', 'Studio', 'All levels', 'prestatyn-group-1'],
    [3, '19:15', 60, 'Yoga', 'prestatyn', 'Studio', 'All levels', 'prestatyn-yoga-1'],
    [3, '18:30', 60, 'Pilates', 'stasaph', 'Studio', 'All levels', 'stasaph-yoga-1'],
    [3, '18:15', 45, 'Club Cycle', 'denbigh', 'Cycle Studio', 'All levels', 'denbigh-cycle-1'],
    [3, '19:15', 60, 'Circuits', 'denbigh', 'Sports Hall', 'All levels', 'denbigh-group-1'],
    [3, '18:00', 60, 'Body Conditioning', 'ruthin', 'Studio', 'All levels', 'ruthin-group-1'],
    [3, '18:30', 60, 'Pilates', 'llangollen', 'Studio', 'All levels', 'llangollen-yoga-1'],
    [3, '17:30', 60, 'Junior Gym', 'rhyl', 'Fitness Suite', 'Age 11–15', 'rhyl-junior-1'],
    [3, '18:00', 60, 'Yoga', 'corwen', 'Studio', 'All levels', 'corwen-yoga-1'],

    [4, '06:30', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [4, '09:30', 45, 'Aqua Aerobics', 'rhyl', 'Main Pool', 'All levels', 'rhyl-aqua-1'],
    [4, '10:30', 60, 'Pilates', 'rhyl', 'Studio 2', 'All levels', 'rhyl-yoga-1'],
    [4, '12:15', 30, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [4, '17:30', 45, 'Studio X', 'rhyl', 'Studio X', 'All levels', 'rhyl-studiox-1'],
    [4, '18:30', 60, 'Circuits', 'prestatyn', 'Sports Hall', 'All levels', 'prestatyn-group-1'],
    [4, '17:45', 45, 'Club Cycle', 'stasaph', 'Studio', 'All levels', 'stasaph-cycle-1'],
    [4, '10:00', 45, 'Aqua Aerobics', 'denbigh', 'Pool', 'All levels', 'denbigh-aqua-1'],
    [4, '17:30', 60, 'Junior Gym', 'denbigh', 'Fitness Suite', 'Age 11–15', 'denbigh-junior-1'],
    [4, '18:00', 45, 'Club Cycle', 'ruthin', 'Studio', 'All levels', 'ruthin-cycle-1'],
    [4, '10:30', 45, 'Aqua Circuits', 'corwen', 'Pool', 'All levels', 'corwen-aqua-1'],
    [4, '18:00', 45, 'Aqua Aerobics', 'nova', 'Pool', 'All levels', 'nova-aqua-1'],

    [5, '08:30', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [5, '09:30', 45, 'BOX12', 'rhyl', 'BOX12 Studio', 'All levels', 'rhyl-box12-1'],
    [5, '10:30', 60, 'Body Conditioning', 'rhyl', 'Studio 1', 'All levels', 'rhyl-group-1'],
    [5, '09:00', 45, 'Circuits', 'prestatyn', 'Sports Hall', 'All levels', 'prestatyn-group-1'],
    [5, '10:00', 60, 'Yoga', 'prestatyn', 'Studio', 'All levels', 'prestatyn-yoga-1'],
    [5, '09:30', 60, 'Body Conditioning', 'stasaph', 'Studio', 'All levels', 'stasaph-group-1'],
    [5, '09:15', 45, 'Club Cycle', 'denbigh', 'Cycle Studio', 'All levels', 'denbigh-cycle-1'],
    [5, '10:15', 60, 'Yoga', 'ruthin', 'Studio', 'All levels', 'ruthin-yoga-1'],
    [5, '10:00', 45, 'Aqua Aerobics', 'nova', 'Pool', 'All levels', 'nova-aqua-1'],

    [6, '09:00', 45, 'Club Cycle', 'rhyl', 'Cycle Studio', 'All levels', 'rhyl-cycle-1'],
    [6, '10:00', 60, 'Yoga', 'rhyl', 'Studio 2', 'All levels', 'rhyl-yoga-1'],
    [6, '10:00', 45, 'Studio X', 'rhyl', 'Studio X', 'All levels', 'rhyl-studiox-1'],
    [6, '10:30', 60, 'Pilates', 'prestatyn', 'Studio', 'All levels', 'prestatyn-yoga-1'],
    [6, '11:00', 45, 'Aqua Aerobics', 'denbigh', 'Pool', 'All levels', 'denbigh-aqua-1'],
    [6, '10:00', 45, 'Aqua Aerobics', 'nova', 'Pool', 'All levels', 'nova-aqua-1']
  ];

  /* ---------------------------------------------------------------------
     6. SWIMMING
     --------------------------------------------------------------------- */
  const swimStages = [
    { name: 'Splash Awards', age: 'Age 3+', desc: 'A gentle, playful start in the water for pre-schoolers — confidence first, technique later.' },
    { name: 'Wave 1–2', age: 'Age 4+', desc: 'Water confidence, floating, gliding and the first independent movement without aids.' },
    { name: 'Wave 3–4', age: 'Progressing', desc: 'Front crawl and backstroke take shape, plus safe entries, exits and treading water.' },
    { name: 'Wave 5–6', age: 'Developing', desc: 'All four strokes refined over longer distances, with turns and surface dives added.' },
    { name: 'Wave 7–8', age: 'Advanced', desc: 'Distance, technique and personal survival — the bridge into clubs, lifesaving and squads.' },
    { name: 'Adult lessons', age: 'Age 16+', desc: 'Beginner, improver and stroke-technique groups. It is genuinely never too late to learn.' }
  ];

  const swimSessions = [
    { name: 'Public swimming', desc: 'Open sessions for all ages. Under-8s must be accompanied by an adult in the water.' },
    { name: 'Lane swimming', desc: 'Dedicated lanes set by pace so you can train without stopping and starting.' },
    { name: 'Parent & toddler', desc: 'Warm, quiet water with toys and floats — ideal for a first splash.' },
    { name: 'Aqua classes', desc: 'Aqua aerobics and aqua circuits: a full workout with almost no joint impact.' },
    { name: 'Women-only sessions', desc: 'Screened, female-staffed sessions at selected centres. Call your centre for times.' },
    { name: 'Swim for all', desc: 'Relaxed, low-sensory sessions for disabled swimmers and their families.' }
  ];

  /* ---------------------------------------------------------------------
     7. FAQs
     --------------------------------------------------------------------- */
  const faqs = [
    { q: 'How do I join?', a: 'Join online in a few minutes, or call in at any centre and the team will set you up on the spot. Bring your bank details for the direct debit and photo ID if you are claiming a concession.' },
    { q: 'Is there a contract?', a: 'Monthly memberships run on a rolling direct debit with a one calendar month notice period. Annual memberships are paid up front and run for 12 months.' },
    { q: 'What does the joining fee cover?', a: 'A £25 joining fee applies to Premium, Core Gym and Over 60s Premium Off-Peak memberships. It covers your account set-up, your induction and your first personalised programme.' },
    { q: 'Can I use every centre?', a: 'Yes. Premium and Premium Plus memberships work at every Denbighshire Leisure centre — train in Rhyl in the morning and swim in Ruthin the same evening if you like.' },
    { q: 'Do I need to book classes?', a: 'Booking is strongly recommended, especially for studio cycling and BOX12. Members can book up to 8 days ahead online or by phone.' },
    { q: 'What age can I use the gym?', a: 'The fitness suite is open from age 16 unsupervised. 11–15s can use the gym in supervised Junior Gym sessions after an induction with a coach.' },
    { q: 'Can I freeze my membership?', a: 'Yes — you can freeze for up to three months in a 12-month period for medical reasons, work or travel. Ask at reception or through Manage my Membership.' },
    { q: 'Do you offer concessions?', a: 'Concession rates are available for over-60s, students, people in receipt of certain benefits and disabled members with a carer. Proof is needed at sign-up.' },
    { q: 'How do swimming lessons work?', a: 'We follow the Swim Wales Learn to Swim programme, from Splash Awards at age 3 through eight waves of teaching. Pay monthly by direct debit or book a 12-week block, and track progress in the parent portal.' },
    { q: 'Is there parking?', a: 'All centres have parking on site or immediately adjacent, including blue badge bays. Nova and SC2 use the seafront car parks.' }
  ];

  /* ---------------------------------------------------------------------
     Helpers
     --------------------------------------------------------------------- */
  const centreById = {};
  centres.forEach(function (c) { centreById[c.id] = c; });

  return {
    centres: centres,
    centreById: centreById,
    attractions: attractions,
    memberships: memberships,
    joiningFee: joiningFee,
    instructors: instructors,
    instructorTypes: instructorTypes,
    roster: ROSTER,
    timetable: timetable,
    classTypes: classTypes,
    days: days,
    swimStages: swimStages,
    swimSessions: swimSessions,
    faqs: faqs
  };
})();
