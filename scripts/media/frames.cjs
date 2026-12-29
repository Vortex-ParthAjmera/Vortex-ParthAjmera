// Compose native, rounded screenshot frames without relying on GitHub CSS.
const fs = require('node:fs');
const path = require('node:path');
const dir = process.argv[2];
const output = process.argv[3] || 'assets/v2';
fs.mkdirSync(path.join(output, 'still'), {recursive:true});

function frame(name, src, height, caption, animated) {
  const inner = height - 42;
  const w = 1024;
  const file = path.join(dir, src + '.webp');
  const body = fs.readFileSync(file).toString('base64');
  const text = 'CodeAnvil · public beta';
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${w}" height="${height}" viewBox="0 0 ${w} ${height}">
<title>${text}</title>
<defs><clipPath id="glass"><rect width="1024" height="${height}" rx="22"/></clipPath></defs>
<g clip-path="url(#glass)">
<rect fill="#101e30" width="1024" height="${height}"/>
<circle cx="26" cy="21" r="5" fill="#ff9277"/><circle cx="43" cy="21" r="5" fill="#ffca7e"/><circle cx="60" cy="21" r="5" fill="#64ddc4"/>
<text x="512" y="27" fill="#c3d4e7" font-size="16" font-family="monospace" text-anchor="middle">${caption}</text>
<image x="0" y="42" width="1024" height="${inner}" preserveAspectRatio="none" xlink:href="data:image/webp;base64,${body}"/>
</g>
<rect x="1" y="1" width="1022" height="${height-2}" rx="21" stroke="#7592b2" stroke-opacity=".38" stroke-width="2" fill="none"/>
</svg>\n`;
  fs.writeFileSync(path.join(output,animated ? '' : 'still',name+'.svg'),svg);
}
frame('codeanvil','codeanvil',608,'codeanvil-gamma.vercel.app',true);
frame('codeanvil','cover',608,'codeanvil-gamma.vercel.app',false);
