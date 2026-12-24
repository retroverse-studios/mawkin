import { run, png } from '../test/run.mjs';
// Takes the picture in the README: nine places in the field, with everyone put where we like
const scenes=[
 [3,6,0,[[0,0],[3,3],[1,4],[5,2],[4,5]]], [3,6,0,[[2,4],[5,4],[3,2],[1,2],[0,0]]], [3,5,0,[[3,4],[1,1],[5,2],[6,5],[0,0]]],
 [3,1,0,[[1,0],[6,0],[6,3],[6,5],[0,6]]], [3,0,0,[[1,3],[6,2],[6,3],[6,5],[0,6]]], [2,3,1,[[4,3],[5,1],[6,5],[0,0],[0,6]]],
 [3,3,2,[[2,5],[4,6],[0,0],[6,0],[0,2]]], [4,3,3,[[2,2],[1,5],[6,6],[6,0],[4,0]]], [3,3,0,[[1,1],[5,1],[6,6],[0,6],[3,4]]]];
const pics=[];
for (const [x,y,f,figs] of scenes) await run(260,(g,n,p)=>{ if(n>=90&&n<100) g.fire(true); if(n>=100&&n<140) g.fire(false);
 if(n>=140) {g.fire(true); g.poke('px',x);g.poke('py',y);g.poke('facing',f); g.poke('thick', f === 0 && figs[4][1] === 4 && x === 3 ? 192 : 0);figs.forEach(([a,b],i)=>{g.poke('figx',a,i);g.poke('figy',b,i);});}
 if(n===240) pics.push(p);}); png(new URL("../docs/field.png", import.meta.url), pics, [4,2], 3);
