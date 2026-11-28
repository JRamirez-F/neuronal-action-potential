// Run both the full reference-recording and extended physiological checks locally.
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
const arg=process.argv[2];
if(!arg){console.error('Usage: node run_audit.mjs "PATH_TO_animation_data"');process.exit(2)}
for(const [file,args] of [['validate.mjs',[resolve(arg)]],['audit.mjs',[]]]){
 const r=spawnSync(process.execPath,[fileURLToPath(new URL(file,import.meta.url)),...args],{stdio:'inherit'});
 if(r.error)throw r.error;
 if(r.status!==0)process.exit(r.status??1);
}
