const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");

const source = fs.readFileSync("static/quote.js", "utf8");
const context = {window:{}, Date};
vm.runInNewContext(source, context);
const q=context.window.ArenaQuote;

test("slot labels use 12-hour clock",()=>{assert.equal(q.slotLabel(6),"6 AM");assert.equal(q.slotLabel(18),"6 PM");assert.equal(q.slotLabel(12),"12 PM");});
test("rupee formatting handles numbers",()=>{assert.match(q.formatRupees(3776),/3,776/);});
test("today ISO is a date string",()=>{assert.match(q.todayISO(),/^\d{4}-\d{2}-\d{2}$/);});
test("quote helper exports expected functions",()=>{assert.equal(typeof q.slotLabel,"function");assert.equal(typeof q.todayISO,"function");});
