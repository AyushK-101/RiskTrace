const assert=require('node:assert/strict'); const {investigate}=require('../evidence.js');
let x=investigate('TX-1',[['A','C'],['C','B']]);assert.equal(x.decision,'MANUAL REVIEW');assert.deepEqual(x.observations.map(o=>o.ids),[['TX-1-FLOW-1'],['TX-1-FLOW-2']]);
x=investigate('TX-2',[]);assert.equal(x.decision,'INSUFFICIENT EVIDENCE');assert.deepEqual(x.observations[0].ids,['TX-2-STATUS']);
x=investigate('TX-3',[['A','C'],['B','C']],{nodes:2,edges:80,hops:2});assert.equal(x.truncated,true);assert.equal(x.records.length,1);
assert.throws(()=>investigate('other',[]));console.log('Evidence retrieval checks passed');

