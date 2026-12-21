/**
 * Scope-epoch and latest-request guards — sanitized JavaScript teaching example.
 *
 * The HarmonyOS client keeps data scoped by (server, account). Late network
 * responses from a previous identity or an older request must not overwrite
 * current UI state. This example illustrates two small primitives used for
 * that job; it is not the ArkTS implementation and does not handle storage,
 * authentication, tokens, or UI rendering.
 *
 * This is a *client-side* consistency guard only. It is not authorization:
 * the server must still enforce identity and permissions.
 */

/**
 * A scope identifies the data domain (for example, "serverA:account42").
 * Activating a different scope invalidates every ticket issued before it.
 * Re-activating the same scope is a no-op.
 */
export class ScopeEpoch {
  #scope = null;
  #epoch = 0;

  get scope() {
    return this.#scope;
  }

  get epoch() {
    return this.#epoch;
  }

  /** Switch to a scope and invalidate previous tickets. */
  activate(scope) {
    if (typeof scope !== "string" || scope.length === 0) {
      throw new TypeError("scope must be a non-empty string");
    }
    if (scope === this.#scope) return this.#epoch;
    this.#scope = scope;
    this.#epoch += 1;
    return this.#epoch;
  }

  /** Capture the current scope/epoch before starting a request. */
  issue() {
    if (this.#scope === null) throw new Error("no active scope");
    return Object.freeze({ scope: this.#scope, epoch: this.#epoch });
  }

  /** True only if the ticket still belongs to the current scope/epoch. */
  accepts(ticket) {
    return (
      ticket !== null &&
      typeof ticket === "object" &&
      ticket.scope === this.#scope &&
      ticket.epoch === this.#epoch
    );
  }
}

/**
 * Per-view "latest request wins" guard. Call next() for every request and
 * keep the returned number; ignore a response when isCurrent() is false.
 */
export class LatestRequest {
  #latest = 0;

  next() {
    this.#latest += 1;
    return this.#latest;
  }

  isCurrent(ticket) {
    return ticket === this.#latest;
  }
}
