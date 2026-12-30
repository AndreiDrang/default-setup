'use strict';

// Invoked by graph.py with a trusted, absolute parser path. Never load project modules.
const { readFileSync } = require('node:fs');
const { Lang, parse } = require(process.argv[2]);
const kinds = ['import_statement', 'export_statement', 'call_expression'];
const rule = { any: kinds.map(kind => ({ kind })) };

function imports(name, text) {
  let lang = Lang.JavaScript;
  if (name.endsWith('.tsx')) lang = Lang.Tsx;
  else if (/\.[cm]?ts$/.test(name)) lang = Lang.TypeScript;
  const root = parse(lang, text).root();
  if (root.find({ rule: { kind: 'ERROR' } })) return null;
  const edges = [];
  for (const node of root.findAll({ rule })) {
    let source = node.field('source');
    let kind = node.kind() === 'import_statement' ? 'import' : 're-export';
    if (node.kind() === 'call_expression') {
      const callee = node.field('function')?.text();
      if (callee !== 'import' && callee !== 'require') continue;
      kind = callee === 'import' ? 'dynamic' : 'require';
      source = node.field('arguments')?.children().find(n => n.isNamed() && n.kind() !== 'comment');
    } else if (!source) {
      continue; // Local export, not a dependency.
    } else if (node.children().some(n => n.kind() === 'type')) {
      kind = `type-${kind}`;
    }
    const spec = source?.kind() === 'string' ? source.text().slice(1, -1) : null;
    edges.push([node.range().start.line + 1, kind, spec]);
  }
  return edges;
}

try {
  const files = JSON.parse(readFileSync(0, 'utf8'));
  const results = Object.entries(files).map(([name, text]) => [name, imports(name, text)]);
  process.stdout.write(JSON.stringify(results));
} catch {
  process.exitCode = 1;
}
