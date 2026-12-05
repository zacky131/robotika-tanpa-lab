import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';

// The Indonesian lesson files in ../course are the single source of truth.
// We only read their raw Markdown (entry.body); src/lib/markdown.ts renders it.
const modul = defineCollection({
  loader: glob({
    pattern: '*.md',
    base: '../course/modul',
    generateId: ({ entry }) => entry.replace(/\.md$/, ''),
    deferRender: true,
  }),
});

const latihan = defineCollection({
  loader: glob({
    pattern: '*/README.md',
    base: '../course/latihan',
    generateId: ({ entry }) => entry.split('/')[0],
    deferRender: true,
  }),
});

export const collections = { modul, latihan };
