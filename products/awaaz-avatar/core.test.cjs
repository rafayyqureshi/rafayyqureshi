const assert = require("node:assert/strict");
const test = require("node:test");
require("./core.js");
const cases = [
  [
    "calculate 25 * 8",
    {
      "type": "calculation",
      "expression": "25 * 8",
      "result": 200
    }
  ],
  [
    "حساب ۲۵ + ۸",
    {
      "type": "calculation",
      "expression": "25 + 8",
      "result": 33
    }
  ],
  [
    "गणना १२ / ३",
    {
      "type": "calculation",
      "expression": "12 / 3",
      "result": 4
    }
  ],
  [
    "5 / 0",
    {
      "type": "invalid"
    }
  ],
  [
    "note: buy milk",
    {
      "type": "note",
      "value": "buy milk"
    }
  ],
  [
    "نوٹ ملاقات کل",
    {
      "type": "note",
      "value": "ملاقات کل"
    }
  ],
  [
    "टाइमर २ मिनट",
    {
      "type": "timer",
      "seconds": 120
    }
  ],
  [
    "timer 100000",
    {
      "type": "invalid"
    }
  ],
  [
    "draw triangle",
    {
      "type": "drawing",
      "shape": "triangle"
    }
  ],
  [
    "بناؤ دائرہ",
    {
      "type": "drawing",
      "shape": "circle"
    }
  ],
  [
    "समय",
    {
      "type": "time"
    }
  ],
  [
    "delete my files",
    {
      "type": "chat",
      "value": "delete my files"
    }
  ],
  [
    "calculate alert(1)",
    {
      "type": "chat",
      "value": "calculate alert(1)"
    }
  ]
];
for (const [input,expected] of cases) test(input,()=>assert.deepEqual(globalThis.Awaaz.parseCommand(input),expected));
