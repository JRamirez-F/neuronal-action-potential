import {simulate,seek,observe,EDU,derive} from './engine.mjs';
import {writeFileSync} from 'node:fs';
// Actual sustained-preview interval vs fine reference, midpoint checks at identical times.
const p={pulses:[[10,1010,100]],end:1510},d=derive(EDU),fine=simulate({...p,sample:.0025,step:.00125});
const rows=[];for(const sample of [.01,.005]){const r=simulate({...p,sample});let ev=0,eg=0,ei=0;for(let k=1;k<fine.t.length;k+=2){const t=fine.t[k],a=seek(r,t),b=observe(fine.y[k],EDU,fine.stim[k],d);ev=Math.max(ev,Math.abs(a.v-b.v));eg=Math.max(eg,...a.states.map((x,j)=>Math.abs(x-b.states[j])));ei=Math.max(ei,...a.currents.map((x,j)=>Math.abs(x-b.currents[j])))}rows.push({sample_ms:sample,voltage_error_mV:ev,state_fraction_error:eg,current_error_uA_cm2:ei});console.log(rows.at(-1))}writeFileSync(new URL('sampling_results.json',import.meta.url),JSON.stringify(rows,null,2));
