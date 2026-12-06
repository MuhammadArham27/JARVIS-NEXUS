import {describe,it,expect} from 'vitest';
import {groups,neutralTitles} from '../../nexus-shell.js';
import {readFileSync} from 'node:fs';
describe('Consolidated navigation contract',()=>{
 it('has exactly eight unique main options',()=>{
  expect(groups.map(x=>x[0])).toEqual(['COMMAND CORE','AI BRAIN','MISSIONS','WORKSPACE & KNOWLEDGE','COMMUNICATIONS','VISION & DEVICES','ANALYTICS','SYSTEM & GUARDIAN']);
 });
 it('maps every static page exactly once',()=>{
  const html=readFileSync(new URL('../../index.html',import.meta.url),'utf8');
  const views=[...html.matchAll(/\bdata-view="([^"]+)"/g)].map(x=>x[1]);
  const entries=groups.flatMap(([,v])=>Object.keys(v));
  expect(new Set(entries).size).toBe(entries.length);
  expect([...new Set(views)].sort()).toEqual([...entries].sort());
  expect(neutralTitles.selftest).toBe('Self-test center');
 });
});
