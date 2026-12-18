import {build} from 'esbuild'
import {readFileSync,writeFileSync} from 'node:fs'
const read=p=>readFileSync(p,'utf8')
const result=await build({entryPoints:['main.js'],bundle:true,minify:true,write:false})
const credits=['three/LICENSE','meshoptimizer/LICENSE.md'].map(p=>read('../node_modules/'+p)).join('\n')
writeFileSync('Neuron-Anatomy.html',read('template.html')+'<script>'+result.outputFiles[0].text+'</script><!--'+credits+'--></html>')
