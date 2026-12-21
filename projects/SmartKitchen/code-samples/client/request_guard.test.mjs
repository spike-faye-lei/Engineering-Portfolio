import test from "node:test";
import assert from "node:assert/strict";

import { LatestRequest, ScopeEpoch } from "./request_guard.mjs";

test("a ticket is accepted until the scope changes", () => {
  const guard = new ScopeEpoch();
  guard.activate("server-a:alice");
  const ticket = guard.issue();
  assert.equal(guard.accepts(ticket), true);

  guard.activate("server-a:bob");
  assert.equal(guard.accepts(ticket), false);
  assert.equal(guard.accepts(guard.issue()), true);
});

test("re-activating the same scope keeps the current epoch", () => {
  const guard = new ScopeEpoch();
  guard.activate("server-a:alice");
  const first = guard.issue();
  const epoch = guard.activate("server-a:alice");
  assert.equal(epoch, first.epoch);
  assert.equal(guard.accepts(first), true);
});

test("tickets cannot be issued before a scope is activated", () => {
  const guard = new ScopeEpoch();
  assert.throws(() => guard.issue(), /no active scope/);
});

test("switching servers invalidates an old-server response", () => {
  const guard = new ScopeEpoch();
  guard.activate("server-a:alice");
  const inFlight = guard.issue();
  guard.activate("server-b:alice");
  assert.equal(guard.accepts(inFlight), false);
});

test("latest request wins for a fast-then-slow pair", () => {
  const latest = new LatestRequest();
  const slow = latest.next();
  const fast = latest.next();
  assert.equal(latest.isCurrent(slow), false);
  assert.equal(latest.isCurrent(fast), true);
});

test("a stale response cannot masquerade as the current one", () => {
  const latest = new LatestRequest();
  const first = latest.next();
  assert.equal(latest.isCurrent(first), true); // accepted before any newer request
  const second = latest.next();
  assert.equal(latest.isCurrent(second), true);
  assert.equal(latest.isCurrent(first), false);
});
