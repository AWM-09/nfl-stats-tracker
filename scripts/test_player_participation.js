'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');

const tracker = fs.readFileSync('tracker.html', 'utf8');
const player = fs.readFileSync('player.html', 'utf8');
const commentary = fs.readFileSync('commentary.html', 'utf8');
const merge = fs.readFileSync('scripts/merge_snap_counts.py', 'utf8');

assert.match(tracker, /games_played:\{label:'Games played \(GP\)',cols:\['games_played'\],sum:true\}/);
assert.match(tracker, /snaps_played:\{label:'Snaps played \(SNAPS\)',cols:\['snaps_played'\],sum:true\}/);
assert.match(tracker, /id="snapCoverageNote"/);
assert.match(tracker, /GP and SNAPS are unavailable before 2012/);
assert.match(tracker, /k==='snaps_played'\|\|Number\(r\[k\]\)!==0/, 'A source-reported zero snap count must remain visible.');
assert.match(player, /sumAvailable\('games_played'\)/);
assert.match(player, /sumAvailable\('snaps_played'\)/);
assert.match(player, /\['GP','games_played'\].*\['SNAPS','snaps_played'\]/);
assert.match(commentary, /games_played/);
assert.match(commentary, /snaps_played/);
assert.match(commentary, /GP and SNAPS are season sums of available player-game rows/);
assert.match(merge, /snap_counts_\{year\}\.csv/);
assert.match(merge, /"games_played"\] = "1"/);
assert.match(merge, /"snaps_played"\] = str\(snaps\)/);

console.log('Player participation fields and coverage integration checks passed.');
