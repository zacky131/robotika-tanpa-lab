// Small progressive enhancements. The site works without JavaScript;
// these only add convenience (copy buttons, theme, progress, email reveal).

const root = document.documentElement;

// ---------- theme ----------
document.querySelector('[data-theme-toggle]')?.addEventListener('click', () => {
  const dark = root.dataset.theme !== 'dark';
  if (dark) root.dataset.theme = 'dark';
  else delete root.dataset.theme;
  localStorage.setItem('rtl-theme', dark ? 'dark' : 'light');
});

// ---------- remember language choice ----------
document.querySelectorAll<HTMLAnchorElement>('[data-set-lang]').forEach((a) =>
  a.addEventListener('click', () => localStorage.setItem('rtl-lang', a.dataset.setLang!)),
);

// ---------- mobile menu ----------
const menuBtn = document.querySelector<HTMLButtonElement>('[data-menu]');
menuBtn?.addEventListener('click', () => {
  const nav = document.getElementById('site-nav');
  const open = nav?.classList.toggle('open') ?? false;
  menuBtn.setAttribute('aria-expanded', String(open));
});

// ---------- copy buttons ----------
const copyLabel = root.dataset.copy ?? 'Copy';
const copiedLabel = root.dataset.copied ?? 'Copied!';
document.querySelectorAll<HTMLButtonElement>('[data-copy-btn]').forEach((btn) => {
  btn.textContent = copyLabel;
  btn.addEventListener('click', async () => {
    const code = btn.closest('figure')?.querySelector('pre')?.innerText ?? '';
    try {
      await navigator.clipboard.writeText(code.replace(/\n$/, ''));
      btn.textContent = copiedLabel;
      btn.classList.add('ok');
      setTimeout(() => { btn.textContent = copyLabel; btn.classList.remove('ok'); }, 1600);
    } catch { /* clipboard blocked: user can still select the text */ }
  });
});

// ---------- email reveal (address is never in the HTML as text) ----------
document.querySelectorAll<HTMLButtonElement>('[data-contact]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const addr = atob(btn.dataset.contact!).split('').reverse().join('');
    const out = btn.parentElement?.querySelector('.contact-out');
    if (out && !out.textContent) {
      const a = document.createElement('a');
      a.href = `mailto:${addr}`;
      a.textContent = addr;
      out.append(a);
    }
    location.href = `mailto:${addr}?subject=${encodeURIComponent(btn.dataset.subject ?? '')}`;
  });
});

// ---------- progress (stored only in this browser) ----------
const KEY = 'rtl-progress';
const readDone = (): string[] => {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '[]'); } catch { return []; }
};
const writeDone = (list: string[]) => localStorage.setItem(KEY, JSON.stringify([...new Set(list)]));

function paintProgress() {
  const done = new Set(readDone());
  document.querySelectorAll<HTMLElement>('[data-progress-id]').forEach((el) => {
    el.classList.toggle('is-done', done.has(el.dataset.progressId!));
  });
}
paintProgress();

const doneBtn = document.querySelector<HTMLButtonElement>('[data-mark-done]');
if (doneBtn) {
  const id = doneBtn.dataset.markDone!;
  const label = doneBtn.querySelector('span')!;
  const sync = () => {
    const on = readDone().includes(id);
    doneBtn.setAttribute('aria-pressed', String(on));
    label.textContent = on ? root.dataset.done! : root.dataset.markdone!;
  };
  sync();
  doneBtn.addEventListener('click', () => {
    const list = readDone();
    writeDone(list.includes(id) ? list.filter((x) => x !== id) : [...list, id]);
    sync();
    paintProgress();
  });
}

// ---------- reading progress bar ----------
const bar = document.querySelector<HTMLElement>('.read-progress');
if (bar) {
  const update = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.setProperty('--p', String(max > 0 ? Math.min(1, scrollY / max) : 0));
  };
  addEventListener('scroll', update, { passive: true });
  update();
}

// ---------- table of contents: highlight the section being read ----------
const tocLinks = [...document.querySelectorAll<HTMLAnchorElement>('.toc a[href^="#"]')];
if (tocLinks.length && 'IntersectionObserver' in window) {
  const byId = new Map(tocLinks.map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
  const headings = [...byId.keys()]
    .map((id) => document.getElementById(id))
    .filter((h): h is HTMLElement => !!h);
  const visible = new Set<string>();
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => (e.isIntersecting ? visible.add(e.target.id) : visible.delete(e.target.id)));
      // Active = last heading above the middle of the screen
      let active = headings[0]?.id;
      for (const h of headings) {
        if (h.getBoundingClientRect().top < innerHeight * 0.4) active = h.id;
      }
      tocLinks.forEach((a) => a.classList.toggle('active', decodeURIComponent(a.hash.slice(1)) === active));
    },
    { rootMargin: '0px 0px -55% 0px' },
  );
  headings.forEach((h) => io.observe(h));
}
