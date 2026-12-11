'use strict';

const trip = JSON.parse(document.getElementById('trip-data').textContent);
const $ = id => document.getElementById(id);
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const all = selector => [...document.querySelectorAll(selector)];
const storageKey = `travel-itinerary:${location.pathname.replace(/[^/]*$/, '')}:${trip.id}`;
const memory = {};
function load(key) {
    if (Object.hasOwn(memory, key)) return memory[key];
    try { return memory[key] = JSON.parse(localStorage.getItem(`${storageKey}:${key}`)) || {}; }
    catch { return memory[key] = {}; }
}
function save(key, value) {
    memory[key] = value;
    try { localStorage.setItem(`${storageKey}:${key}`, JSON.stringify(value)); } catch { /* still works for this session */ }
}

const dateFmt = new Intl.DateTimeFormat('en-GB', {dateStyle:'medium', timeZone:'UTC'});
const monthFmt = new Intl.DateTimeFormat('en-GB', {month:'long', year:'numeric', timeZone:'UTC'});
const week = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const calendarWeek = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const stamp = date => Date.parse(`${date}T00:00:00Z`);
const utcDate = time => new Date(time).toISOString().slice(0, 10);
function today() {
    const now = new Date();
    return utcDate(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()));
}
const dayMonth = date => `${+date.slice(8)}.${+date.slice(5, 7)}`;
const brief = date => `${dayMonth(date)}.`;
const fullDate = date => `${brief(date)}${date.slice(0, 4)}`;
const range = (a, b) => a === b ? fullDate(a) : `${a.slice(0, 4) === b.slice(0, 4) ? brief(a) : fullDate(a)} – ${fullDate(b)}`;
const isWeekend = dow => dow === 0 || dow === 6;

function workClass(day) {
    if (!day.tags.includes('ho')) return '';
    const work = day.schedule.find(t => t.type === 'work' || /home office/i.test(t.text));
    const match = work?.time.match(/(\d{1,2}):(\d{2})\s*[-–—]\s*(\d{1,2}):(\d{2})/);
    if (!match) return 'ho-full';
    const [, startH, startM, endH, endM] = match.map(Number);
    const minutes = ((endH - startH) * 60 + endM - startM + 1440) % 1440;
    return minutes && minutes <= 240 ? 'ho-third' : minutes > 240 && minutes < 480 ? 'ho-half' : 'ho-full';
}
const phases = trip.chapters.map(phase => ({...phase, days: phase.days.map(day => ({...day, phase}))}));
const days = phases.flatMap(phase => phase.days);
const dates = new Map(days.map(day => [day.date, day]));
const desktopFilters = all('[data-filter]');
const filterButtons = [];
for (const button of desktopFilters) {
    const mobile = button.cloneNode(true);
    mobile.className = 'menu-item mobile-filter';
    mobile.querySelector('svg').setAttribute('class', 'menu-icon');
    mobile.querySelector('span').className = '';
    $('menuDropdown').append(mobile);
    filterButtons.push(button, mobile);
}
const tagNames = {ho:'Remote work', car:'Car', bike:'Bike', onsen:'Wellness', meet:'Meetup', flight:'Flight'};
const tagIcons = Object.fromEntries(desktopFilters.map(b => [b.dataset.filter, b.querySelector('svg').outerHTML.replace('filter-icon', 'tag-icon')]));
const icon = (paths, cls = 'section-icon') => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">${paths}</svg>`;
const pinShape = '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 1118 0z"/><circle cx="12" cy="10" r="3"/>';
const detailIcons = {
    Schedule: icon('<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>'),
    Accommodation: icon('<path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-4h6v4"/>'),
    Places: icon(pinShape),
    'Daily tasks': icon('<path d="M9 11l3 3 8-8M20 12v6a2 2 0 01-2 2H6a2 2 0 01-2-2V6a2 2 0 012-2h9"/>'),
    'Notes and tips': icon('<path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8zM14 2v6h6M16 13H8M16 17H8M10 9H8"/>'),
};
const external = (url, label, cls = '') => `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer" class="${cls}">${esc(label)}</a>`;
const noteList = notes => notes.map(note => `<div class="note-item${note.startsWith('⚠') ? ' warning' : ''}"><span class="note-marker" aria-hidden="true">${icon('<circle cx="12" cy="12" r="3"/>', 'text-icon')}</span><span class="note-text">${esc(note)}</span></div>`).join('');
const detailTitle = title => `<h4 class="detail-title">${detailIcons[title] || ''}${title}</h4>`;
const detail = (title, body, full = false) => `<section class="detail-section${full ? ' full-width' : ''}">${detailTitle(title)}${body}</section>`;
const empty = message => `<p class="empty-state">${message}</p>`;

function checkbox(id, label, done, cls) {
    return `<button type="button" class="${cls}${done ? ' done' : ''}" data-check="${esc(id)}" aria-label="${esc(label)}" aria-pressed="${done}"></button>`;
}
function renderTasks() {
    const saved = load('tasks');
    const ordered = [...trip.tasks].sort((a, b) => (a.date || '9999').localeCompare(b.date || '9999'));
    const group = (heading, tasks) => tasks.length ? `<h3 class="task-group-title">${heading}</h3>` + tasks.map(t => {
        const done = Boolean(saved[t.id]);
        const status = t.date === today() ? 'today' : !done && t.date < today() ? 'late' : '';
        return `<div class="task-item-compact">${checkbox(t.id,t.text,done,'task-cb')}
            <span class="task-dot ${t.priority}" title="${t.priority === 'high' ? 'High priority' : 'Normal priority'}"></span>
            ${t.date ? `<time class="task-date ${status}" datetime="${t.date}">${brief(t.date)}</time>` : ''}
            <span class="task-text${done ? ' done' : ''}">${esc(t.text)}</span></div>`;
    }).join('') : '';
    $('tasksMobile').innerHTML = ordered.length ? group('By due date', ordered.filter(t => t.date)) + group('No fixed date', ordered.filter(t => !t.date)) : empty('No tasks yet.');
}

function hotelHtml(hotel) {
    return hotel.url ? external(hotel.url, hotel.name, 'hotel-link') : esc(hotel.name);
}
function hotelBadges(hotel) {
    const providerStyles = new Map([
        ['trip', 'trip'], ['agoda', 'agoda'], ['booking', 'booking'], ['booking.com', 'booking'],
        ['japanican', 'japanican'], ['ikyu', 'ikyu'], ['revolut', 'revolut'], ['hotel web', 'hotelweb'], ['klook', 'klook'],
    ]);
    const check = '<path d="M20 6L9 17l-5-5"/>';
    const pay = '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/>';
    const meal = '<path d="M3 2v7c0 1.1 1 2 2 2h4a2 2 0 002-2V2M7 2v20M21 15V2l-4 6 4 6v8"/>';
    const cancel = '<path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0zM12 9v4M12 17h.01"/>';
    const badge = (cls, label, shape = '') => `<span class="hotel-badge badge-${cls}">${shape ? icon(shape, 'badge-icon') : ''}${esc(label)}</span>`;
    return [hotel.provider && badge(providerStyles.get(hotel.provider.toLowerCase()) || 'hotelweb', hotel.provider),
            hotel.payment === 'paid' && badge('paid', 'Paid', check),
            hotel.payment === 'on-site' && badge('onsite', 'Pay on arrival', pay),
            hotel.cancel && badge('cancel', `Cancel by ${fullDate(hotel.cancel)}`, cancel),
            hotel.meals && badge(/half[ -]board/i.test(hotel.meals) ? 'halfboard' : 'breakfast', hotel.meals, meal)].filter(Boolean).join('');
}
function renderDays() {
    $('days').innerHTML = days.map(day => {
        const dow = new Date(stamp(day.date)).getUTCDay();
        const tags = day.tags.map(tag => `<span class="tag-box" title="${tagNames[tag]}" aria-label="${tagNames[tag]}">${tagIcons[tag] || '✈'}</span>`).join('');
        const schedule = day.schedule.map(t => `<div class="tl-item"><div class="tl-dot ${t.type}"></div>
            ${t.time ? `<div class="tl-time">${esc(t.time)}</div>` : ''}<div class="tl-text">${esc(t.text)}</div>${t.note ? `<div class="tl-note">${esc(t.note)}</div>` : ''}</div>`).join('');
        const hotel = day.hotel;
        const places = day.places.map(p => {
            const url = p.url || 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(p.coords?.join(',') || [p.name, day.location, trip.title].filter(Boolean).join(', '));
            return `<a class="poi-link" href="${esc(url)}" target="_blank" rel="noopener noreferrer">${icon(pinShape, 'poi-icon')}${esc(p.name)}</a>`;
        }).join('');
        const daily = day.tasks.map(t => {
            const key = `${day.date}:${t.id}`;
            const done = Boolean(load('daily')[key]);
            return `<div class="day-task-item${done ? ' done' : ''}">${checkbox(key,t.text,done,'day-task-cb')} <span class="task-text-content">${esc(t.text)}</span></div>`;
        }).join('');
        const details = [schedule && detail('Schedule', `<div class="timeline">${schedule}</div>`),
            hotel && detail('Accommodation', `<div class="hotel-card"><div><div class="name">${hotelHtml(hotel)}</div>
                ${hotel.note ? `<div class="meta">${esc(hotel.note)}</div>` : ''}<div class="hotel-badges">${hotelBadges(hotel)}</div></div><div class="price">${esc(hotel.price)}</div></div>`),
            places && `<section class="detail-section full-width"><div class="detail-title-row">${detailTitle('Places')}${tags ? `<div class="mobile-tags">${tags}</div>` : ''}</div><div class="poi-list">${places}</div></section>`,
            daily && detail('Daily tasks', `<div class="day-tasks-list">${daily}</div>`, true),
            day.notes.length && `<section class="notes-section full-width">${detailTitle('Notes and tips')}<div class="notes-content">${noteList(day.notes)}</div></section>`,
            day.links.length && detail('Links', `<div class="poi-list">${day.links.map(l => external(l.url,l.label,'poi-link')).join('')}</div>`, true),
        ].filter(Boolean).join('');
        return `<article class="day-card" id="day-${day.number}" data-number="${day.number}" data-tags="${day.tags.join(' ')}">
            <button type="button" class="day-head" aria-expanded="false" aria-controls="body-${day.number}">
                <span class="day-num-box ${isWeekend(dow) ? 'weekend' : 'weekday'} ${workClass(day)}"><time class="day-n" datetime="${day.date}">${dayMonth(day.date)}</time><span class="day-dow">${week[dow]}</span></span>
                <span class="day-info"><span class="day-title">${esc(day.location || day.title)}<span class="day-weather-inline" id="wx-short-${day.number}"></span></span>
                    ${day.location || day.subtitle ? `<span class="day-subtitle">${esc([day.location && day.title, day.subtitle].filter(Boolean).join(' – '))}</span>` : ''}</span>
                <span class="day-hotel"><span class="hotel-name">${esc(hotel?.name)}</span><span class="day-hotel-row"><span class="day-hotel-icons">${tags}</span>${hotel?.price ? `<span class="hotel-price">${esc(hotel.price)}</span>` : ''}</span></span>
                <span class="expand-btn" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg></span>
            </button>
            <div class="day-body" id="body-${day.number}" inert><div class="day-body-inner"><div id="wx-detail-${day.number}"></div>
                ${tags && !places ? `<div class="mobile-tags">${tags}</div>` : ''}<div class="detail-grid">${details || empty('No details yet.')}</div></div></div>
        </article>`;
    }).join('') + `<p class="empty-state" id="no-days"${days.length ? ' hidden' : ''}>${days.length ? 'No days match your search or filters.' : 'The itinerary is empty. Add your first day to trip.json.'}</p>`;
}

function setExpanded(card, open) {
    card.classList.toggle('expanded', open);
    card.querySelector('.day-head').setAttribute('aria-expanded', open);
    card.querySelector('.day-body').inert = !open;
}
function selectDay(number, smooth = true, focus = true) {
    const card = $(`day-${number}`);
    if (!card) return;
    if (card.classList.contains('hidden')) {
        setSearch('');
        filterButtons.forEach(b => { b.classList.remove('active'); b.setAttribute('aria-pressed', 'false'); });
        applyFilters();
    }
    closeModal(false);
    setExpanded(card, true);
    if (focus) card.querySelector('.day-head').focus({preventScroll:true});
    const top = card.getBoundingClientRect().top + window.scrollY - document.querySelector('.sticky-header').offsetHeight - 8;
    window.scrollTo({top, behavior: smooth && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 'smooth' : 'auto'});
}

function renderProgress() {
    const current = today();
    $('progressStrip').innerHTML = days.length ? `<div class="progress-phases">${phases.map(phase => `<div class="progress-phase" style="--phase-color:${phase.color}">
        <div class="phase-label" title="${esc(phase.title)}">${esc(phase.label || phase.title)}</div><div class="phase-days">${phase.days.map(d => `<button type="button" class="day-block${d.date < current ? ' complete' : ''}${d.date === current ? ' current' : ''}" ${d.date === current ? 'aria-current="date"' : ''} data-jump="${d.number}" title="${esc(`${brief(d.date)} ${d.title}`)}" aria-label="${esc(`Day ${d.number}: ${d.title}`)}">${d.number}</button>`).join('')}</div></div>`).join('<div class="phase-separator"></div>')}</div>` : '';
    $('progressStrip').hidden = !days.length;
    const block = $('progressStrip').querySelector('.current');
    if (block) $('progressStrip').scrollLeft = block.offsetLeft - $('progressStrip').clientWidth / 2;
}
function renderCalendar(target) {
    const current = today();
    const months = new Map();
    days.forEach(day => {
        const month = day.date.slice(0, 7);
        const bounds = months.get(month) || [+day.date.slice(8), 0];
        bounds[1] = +day.date.slice(8);
        months.set(month, bounds);
    });
    $(target).innerHTML = [...months].map(([month, [start, end]]) => {
        const first = stamp(`${month}-${String(start).padStart(2, '0')}`);
        const offset = (new Date(first).getUTCDay() + 6) % 7;
        let grid = calendarWeek.map(d => `<span class="calendar-header" title="${d}" aria-label="${d}">${d[0]}</span>`).join('');
        grid += '<span class="calendar-day empty"></span>'.repeat(offset);
        for (let n=start; n<=end; n++) {
            const date = `${month}-${String(n).padStart(2,'0')}`;
            const d = dates.get(date);
            if (!d) { grid += '<span class="calendar-day empty"></span>'; continue; }
            const dow = new Date(stamp(date)).getUTCDay();
            grid += `<button type="button" class="calendar-day ${isWeekend(dow) ? 'weekend' : 'weekday'} ${workClass(d)}${date === current ? ' today' : ''}" data-jump="${d.number}" data-tags="${d.tags.join(' ')}" aria-label="${esc(`${dateFmt.format(stamp(date))}: ${d.title}`)}" title="${esc(d.title)}">${n}</button>`;
        }
        return `<h3 class="calendar-month">${monthFmt.format(first)}</h3><div class="calendar-grid">${grid}</div>`;
    }).join('') || empty('No days planned yet.');
}

let query = '';
const normalize = s => s.toLocaleLowerCase('en-GB').normalize('NFD').replace(/\p{Diacritic}/gu, '');
function applyFilters() {
    const filters = filterButtons.filter(b => b.classList.contains('active')).map(b => b.dataset.filter);
    const matchesTags = el => !filters.length || filters.some(tag => el.dataset.tags.split(' ').includes(tag));
    let count = 0;
    all('.day-card').forEach(card => {
        const show = matchesTags(card) && normalize(card.textContent).includes(query);
        card.classList.toggle('hidden', !show);
        if (show) count++;
    });
    all('.calendar-day[data-tags]').forEach(el => el.classList.toggle('dimmed', !matchesTags(el)));
    $('no-days').hidden = count !== 0;
}
function setSearch(value) {
    query = normalize(value.trim());
    for (const id of ['search','searchHeader']) {
        const input = $(id);
        input.value = value;
        input.parentElement.classList.toggle('has-value', Boolean(value));
        input.parentElement.querySelector('button').classList.toggle('visible', Boolean(value));
    }
    applyFilters();
}

function renderViews() {
    $('hotelsContent').innerHTML = days.filter(d => d.hotel).map(d => `<div class="hotel-row"><time class="hotel-date" datetime="${d.date}">${dayMonth(d.date)}</time><span class="hotel-name">${hotelHtml(d.hotel)}</span><span class="hotel-badges">${hotelBadges(d.hotel)}</span><span class="hotel-price">${esc(d.hotel.price)}</span></div>`).join('') || empty('No accommodation yet.');
    $('contactsContent').innerHTML = trip.contacts.map(c => `<div class="view-item"><strong>${esc(c.name)}</strong><span>${esc(c.detail)}</span>${c.url ? external(c.url,'Open') : ''}</div>`).join('') || empty('No contacts yet.');
    $('transportContent').innerHTML = trip.transport.map(t => `<div class="transport-row"><time class="transport-date" datetime="${t.date}">${brief(t.date)}</time><span class="transport-route">${t.url ? external(t.url,t.route) : esc(t.route)}</span><span class="transport-badges">${t.type ? `<span class="transport-badge provider">${esc(t.type)}</span>` : ''}</span><span class="transport-time">${esc(t.time)}</span></div>`).join('') || empty('No transport planned yet.');
    $('linksContent').innerHTML = trip.links.map(l => `<a class="link-item" href="${esc(l.url)}" target="_blank" rel="noopener noreferrer"><span class="link-name">${esc(l.label)}</span><span class="link-desc">${esc(l.description)}</span></a>`).join('') || empty('No links yet.');
    $('summaryStats').innerHTML = days.length ? `<span>${range(days[0].date, days.at(-1).date)}</span><span>•</span><span>Days planned: ${days.length}</span>` : '';
    $('summaryContent').innerHTML = phases.map(p => `<div class="overview-phase" style="--phase-color:${p.color}"><div class="phase-bar"></div><div class="phase-info"><strong class="phase-name">${esc(p.title)}</strong><span class="phase-dates">${range(p.days[0].date,p.days.at(-1).date)}</span></div><div class="phase-places">${esc(p.intro)}</div></div>`).join('') || empty('No stages yet.');
}

function updateCountdown() {
    const el = $('countdown');
    if (!days.length || today() > days.at(-1).date) { el.hidden = true; return; }
    const delta = Math.round((stamp(today()) - stamp(days[0].date)) / 86400000);
    el.className = 'countdown ' + (delta < 0 ? 'before' : delta > 0 ? 'after' : 'zero');
    el.setAttribute('aria-label', delta < 0 ? `Days until departure: ${-delta}` : `Days since departure: ${delta}`);
    const number = String(Math.abs(delta)).padStart(3, '0');
    el.innerHTML = `<span class="countdown-sign" aria-hidden="true">${delta < 0 ? '-' : delta > 0 ? '+' : ''}</span>` + [...number].map(n =>
        `<span class="digit-wrapper" aria-hidden="true"><span class="digit-roll">${Array.from({length: 10}, (_, i) => `<span>${9 - i}</span>`).join('')}</span></span>`
    ).join('');
    const motion = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.querySelectorAll('.digit-roll').forEach((roll, i) => {
        const end = `translateY(-${(9 - Number(number[i])) * 1.3}em)`;
        roll.style.transform = end;
        if (motion) roll.animate([{transform: 'translateY(0)'}, {transform: end}], {
            delay: 100 + i * 150, duration: 800 + i * 250, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards',
        });
    });
}
function updateClocks() {
    const now = new Date();
    const slots = [['tzJpMobile','tzJpSidebar'],['tzCzMobile','tzCzSidebar']];
    slots[trip.clocks.length >= 2 ? 1 : 0].push('tzPragueMobile');
    for (const [index, ids] of slots.entries()) {
        const config = trip.clocks[index];
        let time = '';
        if (config) {
            try { time = new Intl.DateTimeFormat('en-GB', {timeZone:config.time_zone,hour:'2-digit',minute:'2-digit'}).format(now); }
            catch { time = '—'; }
        }
        for (const id of ids) {
            const el = $(id);
            el.textContent = time;
            const block = el.closest('.tz-block');
            (block || el).hidden = !config;
            if (block && config) block.querySelector('.tz-label').textContent = config.label;
            if (!block && config) el.setAttribute('aria-label', `${config.label}: ${time}`);
        }
    }
    all('.tz-mobile, .sidebar-timezone').forEach(el => {el.hidden = !trip.clocks.length;});
}

let activeModal, modalTrigger;
const closeMenu = () => { $('menuDropdown').classList.remove('open'); $('menuBtn').setAttribute('aria-expanded','false'); };
function openModal(id, trigger) {
    closeMenu();
    activeModal = $(id);
    modalTrigger = trigger;
    activeModal.classList.add('visible');
    document.body.classList.add('modal-open');
    activeModal.querySelector('[data-close]').focus();
}
function closeModal(restore = true) {
    if (!activeModal) return;
    activeModal.classList.remove('visible');
    document.body.classList.remove('modal-open');
    activeModal = null;
    if (restore) (modalTrigger?.getClientRects().length ? modalTrigger : $('menuBtn')).focus();
}
const modals = {tasks:'taskModal', links:'linksModal', calendar:'calendarModal', overview:'overviewModal', hotels:'hotelsModal', contacts:'contactsModal', transport:'transportModal'};
all('.task-modal').forEach((el, index) => {
    el.setAttribute('role','dialog'); el.setAttribute('aria-modal','true');
    el.querySelector('h2').id = `modal-heading-${index}`;
    el.setAttribute('aria-labelledby', `modal-heading-${index}`);
});
$('menuBtn').addEventListener('click', () => $('menuBtn').setAttribute('aria-expanded', $('menuDropdown').classList.toggle('open')));
document.addEventListener('click', e => {
    if (!e.target.closest('.menu-container')) closeMenu();
    const btn = e.target.closest('button');
    if (btn?.dataset.jump) return selectDay(btn.dataset.jump);
    if (btn?.dataset.close || e.target === activeModal) return closeModal();
    if (!btn) return;
    const modal = modals[btn.dataset.modal || btn.dataset.view];
    if (modal) return openModal(modal, btn);
    if (btn.dataset.action === 'print') { closeMenu(); return window.open('./pruvodce.html', '_blank', 'noopener'); }
    if (btn.dataset.action === 'weather') { closeMenu(); return updateWeather(true); }
    if (btn.dataset.filter) {
        const active = !btn.classList.contains('active');
        filterButtons.filter(b => b.dataset.filter === btn.dataset.filter).forEach(b => {
            b.classList.toggle('active', active);
            b.setAttribute('aria-pressed', active);
        });
        return applyFilters();
    }
    if (btn.classList.contains('search-clear')) { setSearch(''); return btn.parentElement.querySelector('input').focus(); }
    if (btn.classList.contains('day-head')) return setExpanded(btn.closest('.day-card'), btn.getAttribute('aria-expanded') === 'false');
    if (btn.dataset.check) {
        const daily = btn.classList.contains('day-task-cb');
        const key = daily ? 'daily' : 'tasks';
        const check = load(key);
        const id = btn.dataset.check;
        check[id] = !check[id];
        save(key, check);
        btn.setAttribute('aria-pressed', check[id]);
        btn.classList.toggle('done', check[id]);
        (daily ? btn.parentElement : btn.parentElement.querySelector('.task-text')).classList.toggle('done', check[id]);
        if (!daily) { const date = btn.parentElement.querySelector('time'); date?.classList.toggle('late', !check[id] && date.dateTime < today()); }
    }
});
document.addEventListener('keydown', e => {
    if (e.key === 'Escape') { if (activeModal) closeModal(); else closeMenu(); }
    if (e.key !== 'Tab' || !activeModal) return;
    const items = [...activeModal.querySelectorAll('a[href], button:not([disabled])')].filter(el => el.getClientRects().length);
    const first = items[0], last = items.at(-1);
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
});
['search','searchHeader'].forEach(id => $(id).addEventListener('input', e => setSearch(e.target.value)));
filterButtons.forEach(b => b.setAttribute('aria-pressed', 'false'));

const WEATHER_MAX_DAYS = 16;
const CLIMATE_START = '1991-01-01';
const CLIMATE_END = '2020-12-31';
const CLIMATE_TTL = 30 * 86400000;
const weatherDays = days.filter(d => d.coords);
const weatherKey = d => `${d.date}:${d.coords.join(',')}`;
// Static seasonal fallback, following the Japan 2026 principle: weather is
// always shown even when the external climate/forecast services are unavailable.
// Values are broad seasonal normals, not a day-specific historical calculation.
const SEASONAL_WEATHER = {
    1: {min:-7,max:1,code:3,desc:'Cold winter; freezing conditions are common'},
    2: {min:-4,max:4,code:3,desc:'Cold and mostly dry winter weather'},
    3: {min:2,max:11,code:2,desc:'Cool spring weather'},
    4: {min:8,max:18,code:2,desc:'Mild spring weather'},
    5: {min:14,max:23,code:2,desc:'Mild and increasingly warm'},
    6: {min:19,max:27,code:2,desc:'Warm and humid; rainy season begins'},
    7: {min:23,max:29,code:3,desc:'Hot, humid and often rainy'},
    8: {min:24,max:30,code:3,desc:'Hot and humid summer weather'},
    9: {min:18,max:26,code:2,desc:'Warm days and cooler evenings'},
    10:{min:10,max:19,code:1,desc:'Mild, generally dry autumn weather'},
    11:{min:3,max:11,code:1,desc:'Cool and increasingly cold'},
    12:{min:-4,max:4,code:3,desc:'Cold winter weather'}
};
function seasonalAverage(day) {
    const month = Number(day.date.slice(5,7));
    const value = SEASONAL_WEATHER[month];
    return value ? {...value, rain:null, wet:null, wind:null, fallback:true} : null;
}
const WEATHER_ICONS = {
    sun: '<svg class="weather-icon wi-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41-1.41"/></svg>',
    partlyCloudy: '<svg class="weather-icon wi-partly" viewBox="0 0 24 24"><path d="M12 2v2M4.93 4.93l1.41 1.41M2 12h2"/><circle cx="12" cy="10" r="4"/><path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/></svg>',
    cloudy: '<svg class="weather-icon wi-cloudy" viewBox="0 0 24 24"><path d="M18 18H6a4 4 0 010-8h.29a6 6 0 0111.42 0H18a4 4 0 010 8z"/></svg>',
    rain: '<svg class="weather-icon wi-rain" viewBox="0 0 24 24"><path d="M16 13v8M8 13v8M12 15v8"/><path d="M20 16.58A5 5 0 0018 7h-1.26A8 8 0 104 15.25"/></svg>',
    snow: '<svg class="weather-icon wi-snow" viewBox="0 0 24 24"><path d="M20 17.58A5 5 0 0018 8h-1.26A8 8 0 104 16.25"/><path d="M8 20h.01M12 21h.01M16 20h.01M12 17h.01"/></svg>',
    storm: '<svg class="weather-icon wi-storm" viewBox="0 0 24 24"><path d="M19 16.9A5 5 0 0018 7h-1.26a8 8 0 10-11.62 9"/><path d="M13 11l-4 6h5l-1 5"/></svg>',
    fog: '<svg class="weather-icon wi-fog" viewBox="0 0 24 24"><path d="M4 14h16M4 10h16M4 18h16"/></svg>',
    flight: '<svg class="weather-icon wi-flight" viewBox="0 0 24 24"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 00-3 0V9l-8 5v2l8-2.5v5.5l-2 1.5v1.5l3.5-1 3.5 1v-1.5l-2-1.5v-5.5l8 2.5z"/></svg>'
};
const weatherIconForCode = code => code === 0 || code === 1 ? WEATHER_ICONS.sun
    : code === 2 ? WEATHER_ICONS.partlyCloudy
    : code === 3 ? WEATHER_ICONS.cloudy
    : code === 45 || code === 48 ? WEATHER_ICONS.fog
    : code >= 51 && code <= 67 || code >= 80 && code <= 82 ? WEATHER_ICONS.rain
    : code >= 71 && code <= 77 || code >= 85 && code <= 86 ? WEATHER_ICONS.snow
    : code >= 95 ? WEATHER_ICONS.storm : WEATHER_ICONS.partlyCloudy;
const weatherLabel = code => code === 0 ? '☀️ Clear' : code <= 3 ? '⛅ Cloudy' : code <= 48 ? '🌫️ Fog' : code <= 67 || (code >= 80 && code <= 82) ? '🌧️ Rain' : code >= 95 ? '⛈️ Thunderstorms' : '🌨️ Snow';
const climateLabel = code => code === 0 ? 'Mostly clear' : code <= 3 ? 'Partly cloudy' : code <= 48 ? 'Foggy' : code <= 67 || (code >= 80 && code <= 82) ? 'Rain is typical' : code >= 95 ? 'Thunderstorms occurred' : 'Snow is possible';
function renderWeather() {
    const forecasts = load('weather');
    const climates = load('climate');
    for (const d of weatherDays) {
        const key = weatherKey(d);
        const forecast = forecasts[key];
        const live = forecast && [forecast.min, forecast.max, forecast.code, forecast.fetched].every(Number.isFinite)
            && Date.now() - forecast.fetched < 86400000 && d.date >= today();
        const climate = climates[key];
        const average = !live && climate && [climate.min, climate.max, climate.rain, climate.wet, climate.wind, climate.code, climate.fetched].every(Number.isFinite)
            && Date.now() - climate.fetched < CLIMATE_TTL;
        const seasonal = !live && !average ? seasonalAverage(d) : null;
        const weather = live ? {code: forecast.code, min: forecast.min, max: forecast.max, isLive:true}
            : average ? {code: climate.code, min: climate.min, max: climate.max, isLive:false}
            : seasonal ? {code: seasonal.code, min: seasonal.min, max: seasonal.max, isLive:false}
            : null;
        const icon = d.tags?.includes('flight') ? WEATHER_ICONS.flight : weather ? weatherIconForCode(weather.code) : WEATHER_ICONS.partlyCloudy;
        const short = live ? `${forecast.max}°` : average ? `${climate.max}° avg.` : seasonal ? `${seasonal.max}° avg.` : 'Weather unavailable';
        const shortEl = $(`wx-short-${d.number}`);
        if (shortEl) shortEl.innerHTML = weather ? `<span class="weather-inline"><span class="weather-inline-icon">${icon}</span><span class="weather-inline-temp">${short}</span></span>` : `<span class="weather-inline">${short}</span>`;
        const details = live
            ? `<div class="weather-detail"><span class="weather-detail-icon">${icon}</span><div class="weather-detail-info"><div class="weather-detail-temp">${forecast.min}–${forecast.max} °C <span class="weather-badge weather-live">Forecast</span></div><div class="weather-detail-desc">${weatherLabel(forecast.code)}</div><div class="weather-detail-extra">${Number.isFinite(forecast.rain) ? `Rain ${forecast.rain} mm` : ''}${Number.isFinite(forecast.wet) ? ` · ${forecast.wet}% chance` : ''}${Number.isFinite(forecast.wind) ? ` · Wind up to ${forecast.wind} km/h` : ''}</div></div></div>`
            : average
                ? `<div class="weather-detail"><span class="weather-detail-icon">${icon}</span><div class="weather-detail-info"><div class="weather-detail-temp">${climate.min}–${climate.max} °C <span class="weather-badge weather-avg">Climate avg. · 1991–2020</span></div><div class="weather-detail-desc">${climateLabel(climate.code)}</div><div class="weather-detail-extra">Average precipitation ${climate.rain} mm · wet days ${climate.wet}% · typical max wind ${climate.wind} km/h</div></div></div>`
                : seasonal
                    ? `<div class="weather-detail"><span class="weather-detail-icon">${icon}</span><div class="weather-detail-info"><div class="weather-detail-temp">${seasonal.min}–${seasonal.max} °C <span class="weather-badge weather-avg">Seasonal avg.</span></div><div class="weather-detail-desc">${seasonal.desc}</div></div></div>`
                    : `<div class="weather-detail"><span class="weather-detail-icon">${icon}</span><div class="weather-detail-info"><div class="weather-detail-desc">Weather data is unavailable for this day.</div></div></div>`;
        const detailEl = $(`wx-detail-${d.number}`);
        if (detailEl) detailEl.innerHTML = details;
    }
}
let weatherBusy = false;
let weatherLoadError = false;
async function updateWeather(manual = false) {
    if (weatherBusy || !trip.weather) return;
    weatherBusy = true;
    const status = $('weather-status');
    if (manual) status.textContent = 'Updating weather data…';
    try {
        weatherLoadError = false;
        await Promise.all([updateClimate(manual), updateForecast(manual)]);
        renderWeather();
        if (manual) status.textContent = 'Weather data updated. Forecasts replace climate averages when available.';
    } catch (error) {
        weatherLoadError = true;
        console.warn('Weather data could not be loaded:', error);
        renderWeather();
        if (manual) status.textContent = 'Some weather data could not be loaded. Cached data remains available.';
    } finally { weatherBusy = false; }
}
async function updateClimate(manual = false) {
    const climates = load('climate');
    const missing = weatherDays.filter(d => {
        const item = climates[weatherKey(d)];
        return !item || !Number.isFinite(item.fetched) || Date.now() - item.fetched >= CLIMATE_TTL;
    });
    if (!missing.length) return;
    const locations = [...new Map(missing.map(d => [d.coords.join(','), d.coords])).values()];
    const next = {...climates};
    let successful = 0;
    let failed = 0;
    for (const coords of locations) {
        try {
            // The archive API requires a timezone for each coordinate in multi-location
            // requests. Querying one location at a time keeps timezone=auto unambiguous.
            const params = new URLSearchParams({
                latitude: String(coords[0]), longitude: String(coords[1]),
                start_date: CLIMATE_START, end_date: CLIMATE_END,
                daily: 'weather_code,temperature_2m_min,temperature_2m_max,precipitation_sum,wind_speed_10m_max',
                timezone: 'auto'
            });
            const response = await fetch(`https://archive-api.open-meteo.com/v1/archive?${params}`);
            if (!response.ok) throw new Error(`Climate API returned HTTP ${response.status}`);
            const result = await response.json();
            const daily = result?.daily;
            if (!daily?.time?.length) throw new Error('Climate API returned no daily data');
            const byMonthDay = new Map();
            daily.time.forEach((date, index) => {
                const monthDay = date.slice(5);
                const bucket = byMonthDay.get(monthDay) || {min:[],max:[],rain:[],wind:[],codes:[],wet:0,count:0};
                const min = daily.temperature_2m_min?.[index], max = daily.temperature_2m_max?.[index];
                const rain = daily.precipitation_sum?.[index], wind = daily.wind_speed_10m_max?.[index], code = daily.weather_code?.[index];
                if (Number.isFinite(min) && Number.isFinite(max)) { bucket.min.push(min); bucket.max.push(max); }
                if (Number.isFinite(rain)) { bucket.rain.push(rain); bucket.wet += rain >= 1 ? 1 : 0; bucket.count++; }
                if (Number.isFinite(wind)) bucket.wind.push(wind);
                if (Number.isFinite(code)) bucket.codes.push(code);
                byMonthDay.set(monthDay, bucket);
            });
            missing.filter(d => d.coords.join(',') === coords.join(',')).forEach(d => {
                const bucket = byMonthDay.get(d.date.slice(5));
                if (!bucket?.min.length) return;
                const counts = new Map();
                bucket.codes.forEach(code => counts.set(code, (counts.get(code) || 0) + 1));
                const mode = [...counts].sort((a,b) => b[1] - a[1])[0]?.[0] ?? 3;
                next[weatherKey(d)] = {
                    min: Math.round(bucket.min.reduce((a,b)=>a+b,0)/bucket.min.length),
                    max: Math.round(bucket.max.reduce((a,b)=>a+b,0)/bucket.max.length),
                    rain: Math.round(bucket.rain.reduce((a,b)=>a+b,0)/Math.max(1,bucket.rain.length)*10)/10,
                    wet: Math.round(bucket.wet/Math.max(1,bucket.count)*100),
                    wind: Math.round(bucket.wind.reduce((a,b)=>a+b,0)/Math.max(1,bucket.wind.length)),
                    code: mode, fetched: Date.now()
                };
            });
            successful++;
        } catch (error) {
            failed++;
            console.warn('Climate data failed for coordinates', coords, error);
        }
    }
    save('climate', next);
    if (failed) weatherLoadError = true;
    if (!successful) throw new Error('No climate locations could be loaded');
}
async function updateForecast(manual = false) {
    const groups = new Map();
    for (const d of weatherDays) {
        const distance = (stamp(d.date) - stamp(today())) / 86400000;
        if (distance < 0 || distance >= WEATHER_MAX_DAYS) continue;
        const key = d.coords.join(',');
        if (!groups.has(key)) groups.set(key, []);
        groups.get(key).push(d);
    }
    if (!groups.size) return;
    const cached = load('weather');
    const pending = [...groups.values()].flat().filter(d => !cached[weatherKey(d)] || Date.now() - cached[weatherKey(d)].fetched >= 3600000);
    if (!pending.length && !manual) return;
    const locations = [...groups.values()];
    const params = new URLSearchParams({
        latitude: locations.map(g => g[0].coords[0]).join(','),
        longitude: locations.map(g => g[0].coords[1]).join(','),
        daily: 'weather_code,temperature_2m_min,temperature_2m_max,precipitation_sum,precipitation_probability_max,wind_speed_10m_max',
        timezone: 'auto', forecast_days: String(WEATHER_MAX_DAYS)
    });
    const response = await fetch(`https://api.open-meteo.com/v1/forecast?${params}`, {cache:'no-store'});
    if (!response.ok) throw new Error('Forecast unavailable');
    const result = await response.json();
    const forecasts = Array.isArray(result) ? result : [result];
    const next = {...cached};
    locations.forEach((group,i) => group.forEach(d => {
        const daily = forecasts[i]?.daily;
        const at = daily?.time?.indexOf(d.date) ?? -1;
        if (at < 0) return;
        const min = daily.temperature_2m_min?.[at], max = daily.temperature_2m_max?.[at], code = daily.weather_code?.[at];
        if ([min,max,code].every(Number.isFinite)) next[weatherKey(d)] = {
            min:Math.round(min), max:Math.round(max), code,
            rain:daily.precipitation_sum?.[at], wet:daily.precipitation_probability_max?.[at],
            wind:daily.wind_speed_10m_max?.[at], fetched:Date.now()
        };
    }));
    save('weather', next);
}

renderDays();
renderTasks();
renderCalendar('sidebarCalendar');
renderCalendar('calendarContent');
renderProgress();
renderViews();
updateCountdown();
updateClocks();
if (trip.clocks.length) setInterval(updateClocks, 30000);
const initialDay = location.hash.match(/^#day-(\d+)$/)?.[1] || dates.get(today())?.number;
if (initialDay) requestAnimationFrame(() => selectDay(initialDay, false, false));
all('[data-action="weather"], #weather-credit').forEach(el => { el.hidden = !trip.weather; });
if (trip.weather) { renderWeather(); updateWeather(); }

if (location.protocol !== 'file:' && 'serviceWorker' in navigator) {
    const reportReady = () => {
        if (navigator.serviceWorker.controller?.scriptURL === new URL('./sw.js', location.href).href) {
            $('offline-status').textContent = 'Ready to use offline.';
        }
    };
    navigator.serviceWorker.addEventListener('controllerchange', reportReady);
    navigator.serviceWorker.register('./sw.js').then(reportReady).catch(() => {
        $('offline-status').textContent = 'Offline setup failed. Reload the page while online to try again.';
    });
}
