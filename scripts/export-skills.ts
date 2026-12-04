import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { files, shareReferences } from './share-references.ts';

const docs = 'https://render.com/docs/cli#1-install-or-upgrade';
const installer = /^- Linux\/macOS: .*https:\/\/raw\.githubusercontent\.com\/render-oss\/cli\/\S*install\.sh.*$/gm;
const workflowStep = /^(?<indent>[ \t]*)- name: Install Render CLI\n(?:(?:\k<indent>)[ \t]+\S.*\n)*/gm;
const aside = /[ \t]*\([^()\n]*install\.sh[^()\n]*\)/g;
const forbidden = /install\.sh|\|\s*(?:sudo\s+)?(?:ba|z)?sh\b|sudo\s+(?:ba|z)?sh\b/;

if (!process.argv[2]) throw new Error('Usage: export-skills.ts <plugin-root>');
const root = resolve(process.argv[2]);
for (const path of files(join(root, 'skills'))) {
  const text = readFileSync(path, 'utf8');
  let updated = text;
  if (path.endsWith('.md')) {
    updated = text.replace(installer, '- Linux/macOS: follow the [Render CLI installation instructions](' + docs + ').')
      .replace(workflowStep, (step, indent) => step.includes('install.sh')
        ? indent + '# Add a step that installs the Render CLI on the runner, following\n' + indent + '# ' + docs + '\n'
        : step)
      .replace(aside, '');
    if (updated !== text) writeFileSync(path, updated);
  }
  if (forbidden.test(updated)) throw new Error('Remote installer command remains in ' + path);
}
shareReferences(root);
