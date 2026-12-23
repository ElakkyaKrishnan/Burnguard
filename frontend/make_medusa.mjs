// Builds public/medusa.html from the theme prompt: the robot only, no dashboard panels.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'

const SIZE = 1.3 // bigger number = smaller robot
const text = readFileSync('medusa_prompt.md', 'utf8').replace(/\r/g, '')
const block = (lang) => {
  const found = text.match(new RegExp('```' + lang + '\\n([\\s\\S]*?)\\n```'))
  if (!found) throw new Error(`No ${lang} block in medusa_prompt.md`)
  return found[1]
}
const camera = 'd = S.dist * portrait'
let js = block('js')
if (!js.includes(camera)) throw new Error('Camera line not found')
js = js.replace(camera, `d = S.dist * portrait * ${SIZE}`)

// ?float holds one calm pose for the small robot on the inner pages
const tour = 'if (playing && !scrub) playT = (playT + dt) % DUR;'
if (!js.includes(tour)) throw new Error('Tour line not found')
js = js.replace(tour, `if (location.search.includes('float')) playT = 21.4; else ${tour}`)

const three = 'https://cdn.jsdelivr.net/npm/three@0.170.0/'
const map = { imports: { three: `${three}build/three.module.js`, 'three/addons/': `${three}examples/jsm/` } }
const hide = '.hud,#tags,#leaders{display:none}html,body,.page{background:transparent}'
mkdirSync('public', { recursive: true })
writeFileSync('public/medusa.html', `<!doctype html><meta charset="utf-8">
<style>${block('css')}
${hide}</style>
<script type="importmap">${JSON.stringify(map)}</script>
${block('html')}
<script type="module">${js}</script>`)
console.log('Made public/medusa.html')
