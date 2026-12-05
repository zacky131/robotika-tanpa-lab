/**
 * Renders course Markdown (the files in ../course) into lesson HTML.
 *
 * We run our own unified pipeline instead of Astro's built-in renderer so the
 * lesson files stay plain GitHub Markdown and the web-only touches live here:
 *  - the first H1 and the "Estimasi / Hasil akhir" line become the page hero
 *  - relative links are rewritten to site pages or GitHub
 *  - 💡 / ⚠️ blockquotes become callouts
 *  - every H2 starts a <section> (goals, quiz, troubleshooting get their own style)
 *  - code blocks get Shiki highlighting, a label and a copy button
 */
import path from 'node:path';
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkRehype from 'remark-rehype';
import rehypeRaw from 'rehype-raw';
import rehypeSlug from 'rehype-slug';
import rehypeShiki from '@shikijs/rehype';
import rehypeStringify from 'rehype-stringify';
import { visit, SKIP } from 'unist-util-visit';
import { toString } from 'hast-util-to-string';
import { toHtml } from 'hast-util-to-html';
import type { Root, Element, ElementContent, RootContent, Text } from 'hast';
import type { Lang } from '../i18n/ui';
import { REPO, REPO_BLOB } from './kurikulum';

export interface MetaItem { label: string; html: string }
export interface Heading { depth: 2 | 3; id: string; text: string }
export interface Rendered {
  html: string;
  title: string;
  meta: MetaItem[];
  headings: Heading[];
}

interface Ctx { lang: Lang; source: string }

const el = (tagName: string, properties: Element['properties'] = {}, children: ElementContent[] = []): Element =>
  ({ type: 'element', tagName, properties, children });
const txt = (value: string): Text => ({ type: 'text', value });
const isEl = (n: unknown, tag?: string): n is Element =>
  !!n && (n as Element).type === 'element' && (!tag || (n as Element).tagName === tag);
const isBlank = (n: RootContent) => n.type === 'text' && !n.value.trim();

/** Pull the first H1 and the "**Label:** value · **Label:** value" line out of the tree. */
function extractHero(tree: Root, out: { title: string; meta: MetaItem[] }) {
  const h1i = tree.children.findIndex((n) => isEl(n, 'h1'));
  if (h1i === -1) return;
  out.title = toString(tree.children[h1i] as Element).trim();
  tree.children.splice(h1i, 1);

  // The meta line is the next element: a blockquote (modules) or a paragraph (exercises).
  let j = h1i;
  while (j < tree.children.length && isBlank(tree.children[j])) j++;
  const next = tree.children[j];
  if (!isEl(next)) return;
  const para = next.tagName === 'blockquote' ? next.children.find((c) => isEl(c, 'p')) : next;
  if (!isEl(para, 'p')) return;
  const first = para.children.find((c) => !(c.type === 'text' && !c.value.trim()));
  if (!isEl(first, 'strong') || !toString(first).trim().endsWith(':')) return;

  let cur: MetaItem | null = null;
  let buf: ElementContent[] = [];
  const flush = () => {
    if (!cur) return;
    cur.html = toHtml({ type: 'root', children: buf })
      .replace(/^[\s·]+|[\s·]+$/g, '');
    out.meta.push(cur);
  };
  for (const c of para.children) {
    if (isEl(c, 'strong') && toString(c).trim().endsWith(':')) {
      flush();
      cur = { label: toString(c).trim().replace(/:$/, ''), html: '' };
      buf = [];
    } else {
      buf.push(c);
    }
  }
  flush();
  tree.children.splice(j, 1);
}

/** Map a repo-relative link to a page on this site, or to GitHub. */
function rewriteHref(href: string, ctx: Ctx): { href: string; external: boolean } {
  if (/^(https?:|mailto:)/.test(href)) return { href, external: true };
  if (href.startsWith('#') || href.startsWith('/')) return { href, external: false };

  const [p, hash = ''] = href.split('#');
  const dir = path.posix.dirname(ctx.source);
  const resolved = path.posix.normalize(path.posix.join(dir, p));
  const anchor = hash ? `#${hash}` : '';

  let m = resolved.match(/^course\/modul\/([^/]+)\.md$/);
  if (m) return { href: `/${ctx.lang}/modul/${m[1]}/${anchor}`, external: false };
  m = resolved.match(/^course\/latihan\/([^/]+)(?:\/README\.md)?\/?$/);
  if (m) return { href: `/${ctx.lang}/latihan/${m[1]}/${anchor}`, external: false };

  const isDir = p.endsWith('/');
  const base = isDir ? `${REPO}/tree/main` : REPO_BLOB;
  return { href: `${base}/${resolved.replace(/\/$/, '')}${anchor}`, external: true };
}

const SECTION_KIND: Record<string, string> = {
  'tujuan-pembelajaran': 'goals', 'learning-objectives': 'goals', 'learning-goals': 'goals',
  'kuis-singkat': 'quiz', 'quick-quiz': 'quiz', 'short-quiz': 'quiz',
  'latihan': 'exercise', 'exercise': 'exercise',
  'pemecahan-masalah': 'troubleshoot', 'troubleshooting': 'troubleshoot',
  'lulus-jika': 'checklist', 'pass-criteria': 'checklist', 'you-pass-if': 'checklist',
  'tugas': 'tasks', 'tasks': 'tasks',
};

const CODE_LABEL: Record<string, string> = {
  bash: 'Terminal', sh: 'Terminal', shell: 'Terminal', powershell: 'PowerShell',
  python: 'Python', py: 'Python', ini: 'Config', yaml: 'YAML', xml: 'XML', text: '',
};

function rehypeLesson(ctx: Ctx, out: Rendered) {
  return () => (tree: Root) => {
    // Links (first, so the hero meta line gets rewritten links too)
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'a' || typeof node.properties.href !== 'string') return;
      const { href, external } = rewriteHref(node.properties.href, ctx);
      node.properties.href = href;
      if (external) {
        node.properties.target = '_blank';
        node.properties.rel = 'noopener';
      }
    });

    extractHero(tree, out);

    // Callouts: blockquotes starting with 💡 or ⚠️
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'blockquote') return;
      const text = toString(node).trim();
      const kind = text.startsWith('💡') ? 'tip' : text.startsWith('⚠️') || text.startsWith('⚠') ? 'warn' : null;
      if (!kind) return;
      visit(node, 'text', (t) => {
        t.value = t.value.replace(/^\s*(💡|⚠️|⚠)\s*/u, '');
      });
      node.tagName = 'aside';
      node.properties = { className: ['callout', `callout-${kind}`] };
    });

    // Answer keys
    visit(tree, 'element', (node) => {
      if (node.tagName === 'details') node.properties.className = ['answers'];
    });

    // Tables scroll sideways on phones
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName !== 'table' || !parent || index === undefined) return;
      parent.children[index] = el('div', { className: ['table-wrap'], tabIndex: 0 }, [node]);
      return SKIP;
    });

    // Code blocks: label + copy button
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName !== 'pre' || !parent || index === undefined) return;
      const lang = String(node.properties['dataLang'] ?? 'text');
      const label = CODE_LABEL[lang] ?? lang.toUpperCase();
      const kind = lang === 'text' ? 'plain' : ['bash', 'sh', 'shell', 'powershell'].includes(lang) ? 'term' : 'code';
      const head = el('div', { className: ['code-head'] }, [
        el('span', { className: ['code-dots'], ariaHidden: 'true' }, [el('i'), el('i'), el('i')]),
        el('span', { className: ['code-label'] }, [txt(label)]),
        el('button', { type: 'button', className: ['code-copy'], dataCopyBtn: '' }, [txt('')]),
      ]);
      parent.children[index] = el('figure', { className: ['code', `code-${kind}`] }, [head, node]);
      return SKIP;
    });

    // Headings for the table of contents
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'h2' && node.tagName !== 'h3') return;
      const id = String(node.properties.id ?? '');
      const text = toString(node)
        .replace(/[\u{1F300}-\u{1FAFF}☀-➿]️?/gu, '')
        .replace(/^(?:Bagian|Langkah|Part|Step)\s+([A-Z0-9]+)\s+—\s+/, '$1 · ')
        .trim();
      out.headings.push({ depth: node.tagName === 'h2' ? 2 : 3, id, text });
    });

    // "Bagian A — Judul" / "Langkah 1 — Judul" → small label above the title
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'h2') return;
      const first = node.children[0];
      if (first?.type !== 'text') return;
      const m = first.value.match(/^((?:Bagian|Langkah|Part|Step)\s+[A-Z0-9]+)\s+—\s+/);
      if (!m) return;
      first.value = first.value.slice(m[0].length);
      node.children.unshift(el('span', { className: ['kicker'] }, [txt(m[1])]));
    });

    // Drop horizontal rules (sections already separate the parts) and wrap each H2 in a section
    const kids = tree.children.filter((n) => !isEl(n, 'hr'));
    const result: RootContent[] = [];
    let section: Element | null = null;
    for (const n of kids) {
      if (isEl(n, 'h2')) {
        const id = String(n.properties.id ?? '');
        const kind = SECTION_KIND[id] ?? (/^bagian-|^part-/.test(id) ? 'part' : /^langkah-|^step-/.test(id) ? 'step' : 'plain');
        section = el('section', { className: ['sec', `sec-${kind}`], ariaLabelledby: id }, [n]);
        result.push(section);
      } else if (section) {
        section.children.push(n as ElementContent);
      } else {
        result.push(n);
      }
    }
    // Leading content before the first H2 is the introduction
    const firstSec = result.findIndex((n) => isEl(n, 'section'));
    const intro = firstSec === -1 ? result : result.slice(0, firstSec);
    if (intro.some((n) => !isBlank(n))) {
      result.splice(0, intro.length, el('div', { className: ['intro'] }, intro as ElementContent[]));
    }
    tree.children = result;
  };
}

export async function renderLesson(markdown: string, ctx: Ctx): Promise<Rendered> {
  const out: Rendered = { html: '', title: '', meta: [], headings: [] };
  const file = await unified()
    .use(remarkParse)
    .use(remarkGfm)
    .use(remarkRehype, { allowDangerousHtml: true })
    .use(rehypeRaw)
    .use(rehypeSlug)
    .use(rehypeShiki, {
      theme: 'vitesse-dark',
      defaultLanguage: 'text',
      fallbackLanguage: 'text',
      transformers: [
        {
          pre(node) {
            node.properties['dataLang'] = this.options.lang;
          },
        },
      ],
    })
    .use(rehypeLesson(ctx, out))
    .use(rehypeStringify)
    .process(markdown);
  out.html = String(file);
  return out;
}
