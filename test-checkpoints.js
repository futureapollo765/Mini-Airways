const assert = require("node:assert/strict");

module.exports = ({
  vm,
  v,
  reset,
  link,
  network,
  click,
  step,
  until,
  hasArt,
  eq,
  mode,
}) => {
  const play = () => click(108, 160);
  const menu = () => click(204, 160);
  const pick = () => click(-143, 102);
  const back = () => click(-60, -104);
  const resume = () => click(60, -104);
  const slots = () => v.AutoCodes.slice();
  const days = () => v.AutoDay.map(Number);
  reset();
  const initial = +v.initial;
  const opening = v.AutoCodes[0];
  assert.match(opening, /^MA1-/);
  assert.equal(v.SaveCode.length, 0);
  link(1, 2);
  click(155, 160);
  until(() => +v.day === 2);
  link(2, 3);
  until(() => +v.day === 3);
  step(1);
  const first = v.AutoCodes[0];
  const firstPax = +v.AutoScore[0];
  assert(firstPax > 0);
  assert.equal(v.AutoCodes[1], opening);
  until(() => +v.day === 5);
  step(1);
  assert.deepEqual(days(), [5, 3, 1]);
  assert.equal(v.AutoCodes[2], opening);
  until(() => +v.day === 7);
  step(1);
  const history = slots();
  assert.deepEqual(days(), [7, 5, 3]);
  assert.equal(v.AutoCodes[2], first);
  assert.equal(new Set(history).size, 3);
  assert.equal(v.SaveCode.length, 0);
  menu();
  pick();
  mode(21);
  step(10);
  hasArt("autosaves", "autoRow1", "autoFocus", "autoLoad");
  click(0, -48);
  eq(v.autoSlot, 3);
  assert(v.Motion[25] > 1 && v.Motion[25] < 3);
  back();
  mode(6);
  assert.deepEqual(slots(), history);
  pick();
  click(0, -48);
  resume();
  mode(1);
  eq(v.paused, 1);
  eq(v.message, 22);
  eq(v.initial, initial);
  eq(v.day, 3);
  eq(v.score, firstPax);
  eq(v.runPax, firstPax);
  eq(network(), 2);
  assert.deepEqual(slots(), [first, history[0], history[1]]);
  const elapsed = +v.elapsed;
  step(25);
  eq(v.elapsed, elapsed);

  // Paused edits count on leaving. Entering the picker itself never saves.
  link(1, 3);
  eq(network(), 3);
  menu();
  click(60, -90);
  mode(10);
  assert.notEqual(v.AutoCodes[0], first);
  const edited = slots();
  click(0, 3);
  click(0, -56);
  mode(21);
  resume();
  eq(network(), 3);
  eq(v.paused, 1);
  eq(v.elapsed, elapsed);
  eq(v.runPax, firstPax);
  menu();
  pick();
  v.AutoCodes[1] = first.slice(0, -1) + "!";
  click(0, -4);
  resume();
  mode(21);
  hasArt("autoError");
  eq(network(), 3);
  eq(v.elapsed, elapsed);
  v.AutoCodes[1] = first;
  back();
  mode(6);
  click(60, -90);
  mode(10);
  assert.deepEqual(slots(), edited);

  // The green flag preserves slot contents but resets competitive credit.
  vm.greenFlag();
  step(10);
  assert.deepEqual(slots(), edited);
  click(0, 3);
  click(0, -56);
  resume();
  mode(1);
  eq(v.runPax, 0);
  eq(network(), 3);
  eq(v.initial, initial);
  eq(v.score, firstPax);
  eq(v.earnedBest, 0);
  play();
  until(() => +v.score > firstPax);
  eq(v.runPax, +v.score - firstPax);
  until(() => +v.ports === 4);
  step(2);
  const stable = slots();
  const before = +v.AutoScore[0],
    credit = +v.AutoCredit[0];
  // Bring the unserved fourth airport to 95% capacity. No alarm yet.
  const extra = 57 - v.Waiting[3];
  const address = 3 * v.Waiting.length;
  v.Queue[address] = +v.Queue[address] + extra;
  v.generated = +v.generated + extra;
  v.Waiting[3] = 57;
  v.nextAuto = v.elapsed;
  step(1);
  eq(v.warning, 0);
  assert.deepEqual(slots(), stable);
  assert(+v.nextAuto > +v.elapsed);
  until(() => +v.mode === 7);
  assert.deepEqual(slots(), stable);
  click(108, -48);
  mode(21);
  back();
  mode(7);
  click(-61, -48);
  mode(1);
  eq(v.day, 5);
  eq(v.paused, 1);
  eq(v.warning, 0);
  eq(v.initial, initial);
  eq(v.score, before);
  eq(v.runPax, credit);
  eq(network(), 3);
  assert.deepEqual(slots(), stable);
  play();
  until(() => +v.score > before);
  eq(v.runPax, credit + +v.score - before);
  console.log(
    "OK rolling autosaves, safe rewind, branch edits, menu and overflow recovery",
  );
};
