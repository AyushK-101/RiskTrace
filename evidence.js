/* Browser-side, deterministic evidence retrieval over fictional case records. */
function investigate(caseId, edges, limits = {nodes: 40, edges: 80, hops: 2}) {
  if (!/^TX-\d+$/.test(caseId)) throw new Error('Invalid case ID');
  if (limits.nodes < 1 || limits.nodes > 40 || limits.edges < 0 || limits.edges > 80 || limits.hops < 0 || limits.hops > 2) throw new Error('Invalid limits');
  const ordered = edges.map(([source,target], i)=>({source,target,id:`${caseId}-FLOW-${i+1}`}));
  const seen = new Set(['C']); let frontier=['C'], truncated=false;
  for(let depth=0; depth<limits.hops; depth++) {
    const next=[];
    for(const node of frontier) for(const edge of ordered) {
      const other=edge.source===node?edge.target:edge.target===node?edge.source:null;
      if(other!==null && !seen.has(other)) { if(seen.size>=limits.nodes){truncated=true;continue;} seen.add(other);next.push(other); }
    }
    frontier=next;
  }
  const eligible=ordered.filter(e=>seen.has(e.source)&&seen.has(e.target));
  if(eligible.length>limits.edges) truncated=true;
  const records=eligible.slice(0,limits.edges), incoming=records.filter(e=>e.target==='C'), outgoing=records.filter(e=>e.source==='C');
  const observations=[];
  if(incoming.length) observations.push({text:`${incoming.length} fictional transaction${incoming.length===1?'':'s'} flow into ${caseId}.`,ids:incoming.map(e=>e.id)});
  if(outgoing.length) observations.push({text:`${caseId} flows to ${outgoing.length} fictional transaction${outgoing.length===1?'':'s'}.`,ids:outgoing.map(e=>e.id)});
  if(!records.length) observations.push({text:truncated?'Retrieval was truncated; no flow records are displayed.':'No connected transactions are available in this example.',ids:[`${caseId}-STATUS`]});
  return {records,observations,truncated,decision:records.length?'MANUAL REVIEW':'INSUFFICIENT EVIDENCE'};
}
if(typeof module!=='undefined') module.exports={investigate};

