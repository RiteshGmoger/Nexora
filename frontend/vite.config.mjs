import { defineConfig } from 'vite'
import tw from '@tailwindcss/vite'
export default defineConfig({ plugins:[tw()], build:{rolldownOptions:{onwarn(warning,report){if(warning.code!=='MODULE_LEVEL_DIRECTIVE')report(warning)}}}, resolve:{alias:{'@':new URL('./src',import.meta.url).pathname}}, esbuild:{jsx:'automatic'}, server:{host:'127.0.0.1',proxy:{'/api':process.env.NEXORA_API_PROXY || 'http://127.0.0.1:8087'}} })
