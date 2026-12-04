import { existsSync, mkdirSync, readdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, relative, resolve } from 'node:path';

export function files(directory: string): string[] {
  if (!existsSync(directory)) return [];
  return readdirSync(directory, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name)).flatMap(entry => {
    const path = join(directory, entry.name);
    if (entry.isSymbolicLink()) throw new Error('Symbolic link in skill payload: ' + path);
    return entry.isDirectory() ? files(path) : [path];
  });
}

const links = /\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+["'][^)]*["'])?\s*\)/g;
function localPath(target: string): string {
  if (/^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(target)) return '';
  return decodeURIComponent(target.split(/[?#]/, 1)[0]);
}

export function shareReferences(root: string) {
  const skills = join(root, 'skills');
  const shared = join(root, 'shared/references');
  const docs = files(skills).filter(path => path.endsWith('.md'));
  const byName = new Map<string, Map<string, string[]>>();
  for (const doc of docs) {
    if (!/^[^/]+\/references\/[^/]+\.md$/.test(relative(skills, doc))) continue;
    const text = readFileSync(doc, 'utf8');
    // Keep references with relative dependencies in the skill that supplies those dependencies.
    if ([...text.matchAll(links)].some(match => localPath(match[1] ?? match[2]))) continue;
    if (/\x60(?:\.{1,2}\/|(?:references|assets|fixtures|scripts)\/)[^\x60]+\x60/.test(text)) continue;
    const name = basename(doc);
    const variants = byName.get(name) ?? new Map<string, string[]>();
    const copies = variants.get(text) ?? [];
    copies.push(doc);
    variants.set(text, copies);
    byName.set(name, variants);
  }

  const moved = new Map<string, string>();
  for (const [name, variants] of byName) {
    const [content, copies] = [...variants].sort((a, b) => b[1].length - a[1].length)[0];
    if (copies.length < 2) continue;
    const target = join(shared, name);
    if (existsSync(target) && readFileSync(target, 'utf8') !== content) throw new Error('Conflicting shared file: ' + target);
    mkdirSync(shared, { recursive: true });
    writeFileSync(target, content);
    for (const copy of copies) {
      moved.set(copy, target);
      unlinkSync(copy);
    }
  }

  for (const doc of [...docs.filter(path => !moved.has(path)), ...files(shared).filter(path => path.endsWith('.md'))]) {
    const text = readFileSync(doc, 'utf8');
    // Match path tokens in links, prose and inline code. Preserve URL paths and Markdown link labels.
    const updated = text.replace(/(?<![\w./:%-])(?:[\w.-]+\/)*[\w.-]+\.md(?![\w-])/g, (token, offset) => {
      if (text[offset - 1] === '[' && text.startsWith('](', offset + token.length)) return token;
      const target = moved.get(resolve(dirname(doc), token));
      return target ? relative(dirname(doc), target) : token;
    });
    if (updated !== text) writeFileSync(doc, updated);
    for (const match of updated.matchAll(links)) {
      const path = localPath(match[1] ?? match[2]);
      if (!path) continue;
      const target = resolve(dirname(doc), path);
      if (!target.startsWith(root + '/') || !existsSync(target)) {
        throw new Error('relative links that do not resolve inside the plugin: ' + relative(root, doc) + ' -> ' + path);
      }
    }
  }
}

if (import.meta.main) {
  if (!process.argv[2]) throw new Error('Usage: share-references.ts <plugin-root>');
  shareReferences(resolve(process.argv[2]));
}
