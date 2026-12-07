// Karry-No-Key accounts: one small helper every page shares.
// Sign-in itself is handled by Supabase in the browser (email + password). The page then sends its
// sign-in token to the Karry-No-Key server, which only ever shows you YOUR songs and points.
window.KNK = (function () {
  let client = null, ready = null, config = null;

  function load() {
    if (ready) return ready;
    ready = (async () => {
      try { config = await (await fetch("/auth-config", { cache: "no-store" })).json(); } catch (e) { config = { enabled: false }; }
      if (!config.enabled) return null;
      const { createClient } = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
      client = createClient(config.url, config.publishableKey, { auth: { persistSession: true, autoRefreshToken: true } });
      return client;
    })();
    return ready;
  }

  async function enabled() { await load(); return !!(config && config.enabled); }

  async function session() {
    const c = await load();
    if (!c) return null;
    const { data } = await c.auth.getSession();
    return data.session || null;
  }

  // fetch() that adds your sign-in token, if you're signed in.
  async function authFetch(url, options) {
    options = Object.assign({}, options || {});
    options.headers = Object.assign({}, options.headers || {});
    const s = await session();
    if (s) options.headers["Authorization"] = "Bearer " + s.access_token;
    return fetch(url, options);
  }

  async function me() {
    if (!(await session())) return null;
    try {
      const resp = await authFetch("/me", { cache: "no-store" });
      return resp.ok ? await resp.json() : null;
    } catch (e) { return null; }
  }

  async function post(url, body) {
    let data = { ok: false, message: "Couldn't reach Karry-No-Key. Try again." };
    try {
      const resp = await authFetch(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                          body: JSON.stringify(body || {}) });
      data = await resp.json();
    } catch (e) {}
    return data;
  }

  // Game points: saved to your account when you're signed in (the server decides how many).
  async function awardPoints(kind) {
    if (!(await session())) return { ok: false, awarded: 0, signedOut: true };
    return post("/me/points", { kind: kind });
  }

  async function onChange(fn) {
    const c = await load();
    if (c) c.auth.onAuthStateChange((_event, s) => fn(s));
  }

  return { load, enabled, session, authFetch, me, post, awardPoints, onChange, client: async () => load() };
})();
