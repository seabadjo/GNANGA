import { build } from 'esbuild';
await build({
    entryPoints: ['entry.js'], bundle: true, minify: true, format: 'iife',
    target: ['chrome80'], outfile: 'babylon-aecm.js', legalComments: 'none', logLevel: 'warning'
});
console.log('ok');
