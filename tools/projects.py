# Rebuilds the project rows after the three hand-written featured projects in index.html,
# each in the featured layout with its own numbers and case study.
# Usage: python3 -I tools/projects.py index.html
import html, re, sys

e = html.escape
EXT = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17 17 7"/><path d="M8 7h9v9"/></svg>'
ARROW = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>'
GH = 'https://github.com/Med-Atir/'

PROJECTS = [
    dict(
        id='semaphores',
        summary='Operating systems coursework at ESI. I wrote both versions and a technical report that compares them and documents their limits.',
        stats=[('2', 'architectures: processes and threads'), ('0', 'OS synchronisation primitives used'), ('O(1)', 'enqueue and dequeue in the thread version')], tag='Systems', year='Nov 2026', kind='ESI course work · Operating systems',
        title='Semaphores from Scratch', img='img/covers/posix.webp',
        alt='Producer and consumer processes sharing a buffer through mmap, synchronised with P and V',
        desc='Dijkstra’s P and V rebuilt without semaphore.h or mutexes, twice: with processes and with threads, to solve the producer–consumer problem.',
        stack='C · Linux · POSIX signals · mmap · pthreads',
        links=[('Source', GH + 'posix-semaphores-from-scratch')],
        problem='Use semaphores without using the ones the OS provides: no <semaphore.h>, no pthread mutex or condition variable. The goal was to see how the execution model (processes or threads) changes memory sharing, how a task is put to sleep, and where races appear on a multi-core CPU.',
        built=[
            'Process version: the buffer and the semaphore state live in anonymous shared memory (mmap with MAP_SHARED), because fork’s copy-on-write would otherwise give each process its own copy. A blocked task stops itself with SIGSTOP and is woken with SIGCONT.',
            'Thread version: the heap is already shared, so the waiting queue is a linked list in O(1). SIGUSR1 is masked with pthread_sigmask and waited for with sigwait, which closes the lost wake-up window.',
            'Two semaphores (full and empty) cross-signal between producer and consumer, so neither one busy-waits and neither one deadlocks.',
        ],
        results='Both versions run the producer–consumer exchange correctly when pinned to one core with taskset, which reproduces the single-processor setting Dijkstra designed for. A French technical report explains each design choice.',
        limits='P and V are not atomic on several cores; the next step is C11 atomics or a spinlock around the critical section. The process version keeps a small lost wake-up window between enqueuing and SIGSTOP.',
    ),
    dict(
        id='netassas',
        summary='My first intrusion detector, written in Python for Windows. It taught me what mattered for detection, and its limits led me to rebuild it natively as NetSentry.',
        stats=[('2', 'models: XGBoost for known attacks, Isolation Forest for outliers'), ('1', 'standalone Windows executable, no Python needed'), ('500', 'clean packets between buffer purges')], tag='Security & ML', year='2026', kind='Personal project · Security & ML',
        title='NetAssas', img='img/covers/netassas.webp',
        alt='NetAssas dashboard above its pipeline: Scapy capture, features, XGBoost, Isolation Forest, firewall',
        desc='A Windows packet sniffer that scores live traffic with machine learning and can block a flagged IP. The Python prototype that NetSentry later replaced.',
        stack='Python · Scapy · Npcap · XGBoost · Isolation Forest · PyQt6',
        links=[('Source', GH + 'NetAssas')],
        problem='I wanted to see whether a light ML model could flag suspicious traffic live on an ordinary Windows machine, and act on it, without a heavy security stack.',
        built=[
            'Capture: Scapy and Npcap sniff live interfaces on a background thread and decode Ethernet, IP, TCP, UDP and ICMP.',
            'Scoring: XGBoost flags known patterns such as floods, brute-force bursts and scans; an Isolation Forest trained on normal traffic flags statistical outliers.',
            'Response: optional blocking of a flagged remote IP through the Windows Firewall (netsh). The local IP is whitelisted so the tool cannot lock its own host out.',
            'A PyQt6 dashboard shows the live feed, protocol mix and alerts. The packet buffer is purged every 500 clean packets to keep memory low, and PyInstaller ships it as a standalone executable.',
        ],
        results='A working end-to-end tool: capture, scoring, alerting and optional blocking in one Windows executable that needs no Python install.',
        limits='Python and per-packet scoring limit throughput, and it runs only on Windows. These limits are why I rebuilt the idea in C++ as NetSentry, with flow-level features and a calibrated two-stage model.',
    ),
    dict(
        id='eclass-desktop',
        summary='Object-oriented programming project at the Faculty of Sciences of El Jadida. I designed it in UML first, then built it alone in C++ and Qt.',
        stats=[('11', 'Qt screens for two roles'), ('1', 'class owns every database query'), ('MVC', 'views never touch the database')], tag='Desktop · C++', year='May 2026', kind='Course project · Object-oriented programming',
        title='E-Class Desktop', img='img/covers/eclass-desktop.webp',
        alt='The E-Class desktop app in Qt: the professor dashboard with class, document and question counts',
        desc='A Qt desktop app where professors run virtual classes and students follow them: documents, videos, homework, announcements and questions.',
        stack='C++ · Qt 6 (Widgets, QSS) · SQLite · CMake · UML',
        links=[('Source', GH + 'E-class-desktop-version-')],
        problem='Course material was spread over email, USB drives and WhatsApp. The brief was a centralised, lightweight tool for the OOP module, without the weight of a large web platform.',
        built=[
            'Adapted MVC: the Qt views never touch the database. One Db class acts as the data controller, so moving from SQLite to PostgreSQL or MySQL means changing a single class.',
            'Lazy loading: objects keep only the IDs of related records, and the full data is fetched when a screen needs it, instead of loading everything into RAM.',
            'Polymorphism and dynamic_cast adapt the same windows to professor and student roles; Qt::WA_DeleteOnClose frees each window when it closes, to avoid leaks while navigating.',
            'Class access codes, enrolment requests, document and video upload with local archiving, homework with deadlines, and a Q&A board. Designed first in UML (Astah).',
        ],
        results='A complete desktop app with separate professor and student dashboards, built from UML and relational models.',
        limits='Single machine: the SQLite file sits next to the executable, so there is no multi-user server. That is what the web version addresses.',
    ),
    dict(
        id='eclass-web',
        summary='Web programming project: the same service as the desktop app, rebuilt for the browser so many users can share it, with no framework.',
        stats=[('8', 'MySQL tables linked by foreign keys'), ('2', 'roles with their own dashboards'), ('0', 'frameworks: native PHP and SQL')], tag='Web · PHP', year='Jun 2026', kind='Course project · Web programming',
        title='E-Class Web', img='img/covers/eclass-web.webp',
        alt='The E-Class web platform home page, with course management, homework tracking and announcements',
        desc='The class-management platform rebuilt for the browser in native PHP and MySQL, so professors and students can use it from anywhere.',
        stack='PHP · MySQL · HTML · CSS · JavaScript · XAMPP · UML',
        links=[('Source', GH + 'E-class-web-version-')],
        problem='Give the same service to many users at once, through a browser, for the Web Programming 2 module, without a framework so every part of the request and session flow is written by hand.',
        built=[
            'Server side in native PHP: login and sign-up, sessions per role, and form handling split into main and secondary CRUD scripts.',
            'Relational MySQL schema with strict primary and foreign keys, and junction tables for many-to-many relations such as students and classes.',
            'Professors create classes, accept or refuse enrolment requests, publish files, announcements and homework, and answer questions. Students join with a class code, download material and track replies.',
            'Use-case and class diagrams (Astah UML) were done before any code.',
        ],
        results='A multi-user web platform covering both roles, with a normalised database that keeps referential integrity.',
        limits='Built and tested on a local XAMPP stack, not deployed. A next version would add prepared statements everywhere, CSRF tokens and password-reset by email.',
    ),
    dict(
        id='sor',
        summary='Matrix algebra assignment at ESI, built with a classmate. The numerical engine and the PyQt6 interface are kept in separate modules.',
        stats=[('10×10', 'largest system solved from the interface'), ('ρ < 1', 'convergence checked before iterating'), ('ω', 'optimal relaxation factor estimated')], tag='Numerical methods', year='Nov 2026', kind='ESI course work · Matrix algebra · Team of 2',
        title='SOR Equation Solver', img='img/covers/sor.webp',
        alt='The SOR solver window with a 10 by 10 system and its iterations',
        desc='A desktop solver for linear systems by successive over-relaxation, which checks convergence before it iterates and shows every step.',
        stack='Python · NumPy · PyQt6',
        links=[('Source', GH + 'SOR_Calculator')],
        problem='Matrix algebra assignment: solve Ax = b with the SOR iterative method, and make the method’s conditions visible instead of hiding them.',
        built=[
            'engine.py holds all the maths in NumPy, separate from the PyQt6 interface (ui.py).',
            'Before iterating it checks for zeros on the diagonal, singularity and ill-conditioning, and computes the spectral radius ρ(B_SOR) to confirm convergence.',
            'A “Best ω” button estimates the optimal relaxation factor. Inputs accept fractions like 1/3 as well as decimals.',
            'Every iteration is shown in a table, followed by a report: time, residual error and a comparison with a direct solve.',
        ],
        results='Systems up to 10×10 are solved with a verified convergence condition and a full iteration history. Built with Houssein Bahssine.',
        limits='Dense matrices only and a 10×10 limit in the interface; large sparse systems would need sparse storage.',
    ),
    dict(
        id='data-analysis',
        summary='Five guided projects with automated tests, completed for the freeCodeCamp Data Analysis with Python certification.',
        stats=[('5', 'projects behind one certificate'), ('~300 h', 'of work, as stated on the certificate'), ('2050', 'sea-level projection from two regressions')], tag='Data', year='Oct 2026', kind='freeCodeCamp certification projects',
        title='Data Analysis with Python', img='img/covers/data-analysis.webp',
        alt='Sea-level chart from the EPA dataset with two linear regressions projected to 2050',
        desc='The five projects behind my freeCodeCamp certification, from a NumPy calculator to time-series and regression charts.',
        stack='Python · Pandas · NumPy · SciPy · Matplotlib · Seaborn',
        links=[('Sea level', GH + 'Sea-Level-Predictor'), ('Page views', GH + 'Page-View-Time-Series-Visualizer'), ('Medical data', GH + 'Medical-Data-Visualizer')],
        problem='Five required projects, each with an automated test suite, to earn the Data Analysis with Python certification.',
        built=[
            'Sea Level Predictor: linear regressions with scipy.stats.linregress on the EPA data, one on 1880–2013 and one from 2000, both projected to 2050.',
            'Page View Time Series Visualizer: cleaned daily forum page views (dropping the top and bottom 2.5%), then line, bar and box plots by year and month.',
            'Medical Data Visualizer: a categorical plot and a correlation heatmap after normalising cholesterol and glucose and computing an overweight flag from BMI.',
            'Demographic Data Analyzer: census statistics with Pandas. Mean-Variance-Standard Deviation Calculator: NumPy statistics along both axes of a 3×3 matrix.',
        ],
        results='The five projects earned the Data Analysis with Python certification, which can be verified from the Credentials section.',
        limits='Guided projects with fixed specifications; NetSentry is where I applied these skills to my own data.',
        extra_links=[('Demographic data', GH + 'Demographic-Data-Analyzer'), ('Mean-variance calculator', GH + 'MVSD_Calculator')],
    ),
]

GHI = '<svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.1.79-.25.79-.56v-2.02c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.74.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.69 5.39-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>'

def article(p, i):
    rev = ' is-reversed' if i % 2 else ''
    stats = ''.join(f'<div class="stat"><dt>{e(l)}</dt><dd>{e(v)}</dd></div>' for v, l in p['stats'])
    def btn(l, u, cls):
        ic = GHI if 'github.com' in u else EXT
        return f'<a class="btn {cls}" href="{u}" target="_blank" rel="noopener noreferrer">{ic}<span>{e(l)}</span></a>'
    links = ''.join(btn(l, u, 'btn-ghost') for l, u in p['links'])
    case_links = ''.join(btn(l, u, 'btn-ghost') for l, u in p['links'] + p.get('extra_links', []))
    return f'''
        <article class="work spot{rev}" id="work-{p['id']}">
            <figure class="work-media">
                <img src="{p['img']}" alt="{e(p['alt'])}" width="1200" height="750" loading="lazy" decoding="async">
            </figure>
            <div class="work-body">
                <p class="eyebrow">{e(p['kind'])} · {e(p['year'])}</p>
                <h3 class="work-title">{e(p['title'])}</h3>
                <p class="work-tagline">{e(p['desc'])}</p>
                <p class="work-summary">{e(p['summary'])}</p>
                <dl class="stats">{stats}</dl>
                <p class="stack">{e(p['stack'])}</p>
                <div class="work-actions">
                    <button type="button" class="btn btn-primary" data-case="{p['id']}" aria-haspopup="dialog"><span>Read the case study</span>{ARROW}</button>
                    {links}
                </div>
            </div>
            <template id="case-{p['id']}">
                <p class="eyebrow">{e(p['kind'])} · {e(p['year'])}</p>
                <h2 class="case-title" id="case-heading">{e(p['title'])}</h2>
                <p class="case-lede">{e(p['desc'])}</p>
                <h3>The problem</h3>
                <p>{e(p['problem'])}</p>
                <h3>What I built</h3>
                <ul>{''.join(f'<li>{e(b)}</li>' for b in p['built'])}</ul>
                <h3>Results</h3>
                <p>{e(p['results'])}</p>
                <h3>Known limits</h3>
                <p>{e(p['limits'])}</p>
                <p class="stack">{e(p['stack'])}</p>
                <div class="work-actions">{case_links}</div>
            </template>
        </article>'''

path = sys.argv[1]
s = open(path, encoding='utf-8').read()
FEATURED_BEFORE = 3   # NetSentry, FAYOU, Sokoban are hand-written above this block
block = '\n        <div class="projects-more" id="projects-more">' + ''.join(article(p, FEATURED_BEFORE + i) for i, p in enumerate(PROJECTS)) + \
        '\n            <p class="more-foot"><a class="text-link" href="https://github.com/Med-Atir" target="_blank" rel="noopener noreferrer">Everything else is on GitHub' + EXT + '</a></p>\n        </div>'
pat = re.compile(r'\n\s*<div class="(?:more|projects-more)"[^>]*>.*?<p class="more-foot">.*?</p>\s*</div>', re.S)
s, n = pat.subn(lambda m: block, s, count=1)
assert n == 1, 'projects block not found'
open(path, 'w', encoding='utf-8').write(s)
print('projects:', len(PROJECTS))
