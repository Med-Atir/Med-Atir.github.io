(function () {
    'use strict';

    var root = document.documentElement;
    root.classList.add('js');

    /* ---------- theme ---------- */
    var themeBtn = document.getElementById('theme-toggle');
    if (themeBtn) {
        themeBtn.addEventListener('click', function () {
            var next = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
            root.setAttribute('data-theme', next);
            try { localStorage.setItem('theme', next); } catch (e) { /* private mode */ }
            var meta = document.querySelector('meta[name="theme-color"]');
            if (meta) meta.setAttribute('content', next === 'light' ? '#fbfbfa' : '#0b0d12');
        });
    }

    /* ---------- header border + mobile menu ---------- */
    var header = document.querySelector('.site-header');
    var nav = document.getElementById('site-nav');
    var navToggle = document.getElementById('nav-toggle');

    function onScroll() {
        if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    function setMenu(open) {
        if (!nav || !navToggle) return;
        nav.classList.toggle('is-open', open);
        navToggle.setAttribute('aria-expanded', String(open));
        navToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    }
    if (navToggle) {
        navToggle.addEventListener('click', function () {
            setMenu(navToggle.getAttribute('aria-expanded') !== 'true');
        });
    }
    if (nav) {
        nav.addEventListener('click', function (e) {
            if (e.target.closest('a')) setMenu(false);
        });
    }
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') setMenu(false);
    });

    /* ---------- active section in the nav ---------- */
    var links = nav ? Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]')) : [];
    if ('IntersectionObserver' in window && links.length) {
        var byId = {};
        links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
        var spy = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (!entry.isIntersecting) return;
                links.forEach(function (a) { a.classList.remove('is-active'); });
                var a = byId[entry.target.id];
                if (a) a.classList.add('is-active');
            });
        }, { rootMargin: '-45% 0px -50% 0px' });
        Object.keys(byId).forEach(function (id) {
            var s = document.getElementById(id);
            if (s) spy.observe(s);
        });
    }

    /* ---------- case-study dialog ---------- */
    var dialog = document.getElementById('case-dialog');
    var content = document.getElementById('case-content');
    var closeBtn = document.getElementById('case-close');
    var lastTrigger = null;

    function openCase(id, trigger) {
        var tpl = document.getElementById('case-' + id);
        if (!dialog || !content || !tpl) return;
        content.innerHTML = '';
        content.appendChild(tpl.content.cloneNode(true));
        lastTrigger = trigger || null;
        if (typeof dialog.showModal === 'function') {
            dialog.showModal();
        } else {
            dialog.setAttribute('open', '');
        }
        document.body.classList.add('has-dialog');
        dialog.scrollTop = 0;
        if (closeBtn) closeBtn.focus();
        if (history.replaceState) history.replaceState(null, '', '#case-' + id);
    }

    function onClosed() {
        document.body.classList.remove('has-dialog');
        if (history.replaceState && location.hash.indexOf('#case-') === 0) {
            history.replaceState(null, '', location.pathname + location.search);
        }
        if (lastTrigger) lastTrigger.focus();
    }

    document.addEventListener('click', function (e) {
        var t = e.target.closest('[data-case]');
        if (t) openCase(t.getAttribute('data-case'), t);
    });
    if (closeBtn) closeBtn.addEventListener('click', function () { dialog.close(); });
    if (dialog) {
        dialog.addEventListener('close', onClosed);
        dialog.addEventListener('click', function (e) {
            if (e.target === dialog) dialog.close();   // click on the backdrop
        });
    }
    if (location.hash.indexOf('#case-') === 0) {
        var id = location.hash.slice(6);
        var t = document.querySelector('[data-case="' + id.replace(/[^a-z0-9-]/gi, '') + '"]');
        if (t) openCase(t.getAttribute('data-case'), t);
    }

    /* ---------- reveal on scroll ---------- */
    var revealables = document.querySelectorAll('.work, .more-item, .tl-item, .cert-group, .section-head');
    if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-visible');
                    io.unobserve(entry.target);
                }
            });
        }, { rootMargin: '0px 0px -8% 0px' });
        Array.prototype.forEach.call(revealables, function (el) {
            el.classList.add('reveal');
            io.observe(el);
        });
    }

    /* ---------- footer year ---------- */
    var year = document.getElementById('year');
    if (year) year.textContent = String(new Date().getFullYear());
})();

/* ---------- "cool" layer: network canvas, terminal typing, count-up, progress, spotlight ---------- */
(function () {
    'use strict';
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    /* scroll progress bar */
    var bar = document.getElementById('progress');
    if (bar) {
        var onScroll = function () {
            var h = document.documentElement.scrollHeight - window.innerHeight;
            bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, window.scrollY / h) : 0) + ')';
        };
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    }

    /* spotlight follows the pointer on cards */
    document.addEventListener('pointermove', function (e) {
        var el = e.target.closest && e.target.closest('.spot');
        if (!el) return;
        var r = el.getBoundingClientRect();
        el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });

    /* count-up on the hero figures */
    var counters = document.querySelectorAll('[data-count]');
    function runCount(el) {
        var to = parseFloat(el.getAttribute('data-count'));
        var dec = parseInt(el.getAttribute('data-dec') || '0', 10);
        var suffix = el.getAttribute('data-suffix') || '';
        var start = null, dur = 1400;
        function step(t) {
            if (start === null) start = t;
            var k = Math.min(1, (t - start) / dur);
            var eased = 1 - Math.pow(1 - k, 3);
            el.textContent = (to * eased).toFixed(dec) + suffix;
            if (k < 1) requestAnimationFrame(step);
        }
        requestAnimationFrame(step);
    }
    if (!reduce && 'IntersectionObserver' in window && counters.length) {
        var co = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (en.isIntersecting) { runCount(en.target); co.unobserve(en.target); }
            });
        }, { threshold: 0.6 });
        Array.prototype.forEach.call(counters, function (c) { co.observe(c); });
    }

    /* terminal: type the lines out once */
    var term = document.getElementById('term-body');
    if (term && !reduce) {
        var html = term.innerHTML;
        var nodes = [];
        var tmp = document.createElement('div');
        tmp.innerHTML = html;
        // Flatten into (text, wrapperClass) chunks so colours survive the typing effect.
        Array.prototype.forEach.call(tmp.childNodes, function (n) {
            if (n.nodeType === 3) nodes.push({ text: n.textContent, cls: null });
            else if (n.classList && n.classList.contains('cursor')) nodes.push({ cursor: true });
            else nodes.push({ text: n.textContent, cls: n.className });
        });
        term.textContent = '';
        var cursor = document.createElement('span');
        cursor.className = 'cursor';
        var i = 0, j = 0, target = null;
        function tick() {
            if (i >= nodes.length) { term.appendChild(cursor); return; }
            var n = nodes[i];
            if (n.cursor) { i++; return tick(); }
            if (!target) {
                target = n.cls ? document.createElement('span') : document.createTextNode('');
                if (n.cls) target.className = n.cls;
                term.appendChild(target);
                term.appendChild(cursor);
            }
            var ch = n.text.charAt(j++);
            if (target.nodeType === 3) target.data += ch; else target.textContent += ch;
            if (j >= n.text.length) { i++; j = 0; target = null; }
            var pause = ch === '\n' ? 320 : (n.cls === 'p' ? 60 : 22);
            setTimeout(tick, pause);
        }
        setTimeout(tick, 500);
    }

    /* hero background: drifting nodes with packets travelling along links */
    var canvas = document.getElementById('hero-net');
    if (!canvas || reduce || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    var hero = canvas.parentElement;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var W = 0, H = 0, nodesN = [], packets = [], running = true, raf = 0;
    var LINK = 150;

    function color() {
        return getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#38bdf8';
    }
    function resize() {
        W = hero.clientWidth; H = hero.clientHeight;
        canvas.width = W * dpr; canvas.height = H * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        var count = Math.round(Math.min(70, (W * H) / 16000));
        nodesN = [];
        for (var k = 0; k < count; k++) {
            nodesN.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.25 });
        }
        packets = [];
    }
    function frame() {
        if (!running) return;
        var c = color();
        ctx.clearRect(0, 0, W, H);
        var links = [];
        for (var a = 0; a < nodesN.length; a++) {
            var n = nodesN[a];
            n.x += n.vx; n.y += n.vy;
            if (n.x < 0 || n.x > W) n.vx *= -1;
            if (n.y < 0 || n.y > H) n.vy *= -1;
            for (var b = a + 1; b < nodesN.length; b++) {
                var m = nodesN[b], dx = n.x - m.x, dy = n.y - m.y, d = Math.sqrt(dx * dx + dy * dy);
                if (d < LINK) {
                    links.push([n, m]);
                    ctx.globalAlpha = (1 - d / LINK) * 0.35;
                    ctx.strokeStyle = c; ctx.lineWidth = 1;
                    ctx.beginPath(); ctx.moveTo(n.x, n.y); ctx.lineTo(m.x, m.y); ctx.stroke();
                }
            }
        }
        ctx.globalAlpha = 0.7; ctx.fillStyle = c;
        nodesN.forEach(function (n) { ctx.beginPath(); ctx.arc(n.x, n.y, 1.6, 0, 6.283); ctx.fill(); });
        if (links.length && packets.length < 14 && Math.random() < 0.08) {
            var l = links[(Math.random() * links.length) | 0];
            packets.push({ a: l[0], b: l[1], t: 0, alert: Math.random() < 0.12 });
        }
        packets = packets.filter(function (p) {
            p.t += 0.012;
            if (p.t >= 1) return false;
            var x = p.a.x + (p.b.x - p.a.x) * p.t, y = p.a.y + (p.b.y - p.a.y) * p.t;
            ctx.globalAlpha = 1;
            ctx.fillStyle = p.alert ? '#f87171' : c;
            ctx.shadowColor = ctx.fillStyle; ctx.shadowBlur = 10;
            ctx.beginPath(); ctx.arc(x, y, p.alert ? 2.8 : 2.2, 0, 6.283); ctx.fill();
            ctx.shadowBlur = 0;
            return true;
        });
        ctx.globalAlpha = 1;
        raf = requestAnimationFrame(frame);
    }
    resize();
    window.addEventListener('resize', function () { resize(); }, { passive: true });
    if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (entries) {
            var vis = entries[0].isIntersecting;
            if (vis && !running) { running = true; raf = requestAnimationFrame(frame); }
            if (!vis) { running = false; cancelAnimationFrame(raf); }
        }).observe(hero);
    }
    document.addEventListener('visibilitychange', function () {
        if (document.hidden) { running = false; cancelAnimationFrame(raf); }
        else if (!running) { running = true; raf = requestAnimationFrame(frame); }
    });
    raf = requestAnimationFrame(frame);
})();

/* ---------- site-wide starfield (subtle echo of the hero network) ---------- */
(function () {
    'use strict';
    var canvas = document.getElementById('bg-net');
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    var W = 0, H = 0, stars = [], raf = 0, last = 0, LINK = 130;

    function accent() {
        return getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#38bdf8';
    }
    function resize() {
        W = window.innerWidth; H = window.innerHeight;
        canvas.width = W * dpr; canvas.height = H * dpr;
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        var n = Math.round(Math.min(95, (W * H) / 13000));
        stars = [];
        for (var i = 0; i < n; i++) {
            stars.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - 0.5) * 0.12, vy: (Math.random() - 0.5) * 0.12,
                         r: 0.8 + Math.random() * 1.3, p: Math.random() * 6.283, tw: 0.4 + Math.random() * 0.9 });
        }
        if (reduce) draw(0);
    }
    function draw(t) {
        var c = accent(), shift = (window.scrollY * 0.12) % H;
        ctx.clearRect(0, 0, W, H);
        var pts = stars.map(function (s) {
            var y = s.y - shift; if (y < 0) y += H;
            return { x: s.x, y: y, r: s.r, a: 0.35 + 0.45 * (0.5 + 0.5 * Math.sin(t / 1000 * s.tw + s.p)) };
        });
        ctx.strokeStyle = c; ctx.lineWidth = 0.6;
        for (var i = 0; i < pts.length; i++) {
            for (var j = i + 1; j < pts.length; j++) {
                var dx = pts[i].x - pts[j].x, dy = pts[i].y - pts[j].y, d = Math.sqrt(dx * dx + dy * dy);
                if (d < LINK) {
                    ctx.globalAlpha = (1 - d / LINK) * 0.3;
                    ctx.beginPath(); ctx.moveTo(pts[i].x, pts[i].y); ctx.lineTo(pts[j].x, pts[j].y); ctx.stroke();
                }
            }
        }
        ctx.fillStyle = c;
        pts.forEach(function (p) { ctx.globalAlpha = p.a; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill(); });
        ctx.globalAlpha = 1;
    }
    function frame(t) {
        if (t - last > 33) {           // ~30 fps is enough for slow drift
            stars.forEach(function (s) {
                s.x += s.vx; s.y += s.vy;
                if (s.x < 0) s.x += W; else if (s.x > W) s.x -= W;
                if (s.y < 0) s.y += H; else if (s.y > H) s.y -= H;
            });
            draw(t); last = t;
        }
        raf = requestAnimationFrame(frame);
    }
    resize();
    window.addEventListener('resize', resize, { passive: true });
    if (reduce) { window.addEventListener('scroll', function () { draw(0); }, { passive: true }); return; }
    document.addEventListener('visibilitychange', function () {
        if (document.hidden) cancelAnimationFrame(raf); else raf = requestAnimationFrame(frame);
    });
    raf = requestAnimationFrame(frame);
})();
