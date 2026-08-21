import test from "node:test";
import assert from "node:assert/strict";
import { calculateAge, calculateRemainingTime } from "./time.js";

test("remaining time separates duration units", () => {
  const now = new Date("2026-01-01T00:00:00Z");
  assert.deepEqual(calculateRemainingTime("2026-01-02T01:02:03Z", now), {
    expired: false, days: 1, hours: 1, minutes: 2, seconds: 3,
  });
});

test("expired countdowns stop at zero", () => {
  assert.equal(calculateRemainingTime("2025-01-01", new Date("2026-01-01")).expired, true);
});

test("age accounts for a birthday that has not happened this year", () => {
  assert.equal(calculateAge("2000-09-19", new Date(2026, 7, 21)).years, 25);
});
