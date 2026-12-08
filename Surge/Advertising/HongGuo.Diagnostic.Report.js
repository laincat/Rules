// Manual, local-only summary. Never echo raw persistent data or request information.
(function () {
  const version = "2026.12.08.1", dayMs = 86400000, maxTime = 8640000000000000;
  const integer = (n, lo, hi) => Number.isSafeInteger(n) && n >= lo && n <= hi;
  const utc = at => {
      if (!integer(at, 0, maxTime)) throw Error();
      return new Date(at).toISOString();
    };
    const stamp = raw => {
      if (raw === null) return null;
      if (typeof raw !== "string" || !/^\d{1,16}$/.test(raw)) throw Error();
      return utc(Number(raw));
    };
  function preloadSummary() {
    try { return { lastRequestUtc: stamp($persistentStore.read("hongguo.diagnostic.state.v3.adPreload.request")) }; }
    catch (_) { return { status: "unavailable" }; }
  }
  function albumSettings() {
    const read = name => $persistentStore.read("hongguo.diagnostic.state.v3.albumSettings." + name);
    const record = raw => {
      if (typeof raw !== "string" || raw.length > 1024) throw Error();
      return JSON.parse(raw);
    };
    try {
      const lastRequestUtc = stamp(read("request")), lastResponseUtc = stamp(read("response"));
      const parsed = read("parsed"), hit = read("lastHit");
      const report = { lastRequestUtc, lastResponseUtc, lastParsed: null, lastFieldHit: null };
      if (parsed !== null) {
        const p = record(parsed);
        if (!["field-found", "field-not-found", "scan-incomplete"].includes(p.result)) throw Error();
        report.lastParsed = { utc: utc(p.at), result: p.result };
      }
      if (hit !== null) {
        const h = record(hit);
        if (typeof h.path !== "string" || !/^\$(?:\[\]|\.(?:data|settings|bda_readersdk_settings_ios|novel_ad_client|series_ad_config|enable_video_album_ad|\*)){0,16}\.enable_video_album_ad$/.test(h.path) ||
          !["null", "array", "object", "string", "number", "boolean"].includes(h.type)) throw Error();
        report.lastFieldHit = { utc: utc(h.at), path: h.path, type: h.type };
      }
      return report;
    } catch (_) { return { status: "unavailable" }; }
  }
  function summary(key, logLimit, sizeLimit, now) {
    try {
      const raw = $persistentStore.read(key);
      if (raw === null) return { status: "no-observations", dailyLogLimit: logLimit, logsRemainingToday: logLimit };
      if (typeof raw !== "string" || raw.length > sizeLimit) return { status: "invalid-state" };
      const s = JSON.parse(raw);
      if (!s || typeof s !== "object" || s.v !== 1 ||
        Object.keys(s).sort().join() !== "day,emittedAt,fieldHits,fingerprints,logs,observedAt,responses,v" ||
        !integer(s.day, 0, 100000000) || !integer(s.observedAt, 0, maxTime) ||
        Math.floor(s.observedAt / dayMs) !== s.day || !integer(s.emittedAt, -1, s.observedAt) ||
        !integer(s.responses, 0, 999999) || !integer(s.fieldHits, 0, 999999) ||
        !integer(s.logs, 0, logLimit) || !Array.isArray(s.fingerprints) || s.fingerprints.length > logLimit) return { status: "invalid-state" };
      const seen = new Set();
      for (const item of s.fingerprints) {
        if (!item || typeof item !== "object" || Object.keys(item).sort().join() !== "at,hash" ||
          typeof item.hash !== "string" || !/^[0-9a-f]{16}$/.test(item.hash) ||
          !integer(item.at, 0, s.emittedAt) || seen.has(item.hash)) return { status: "invalid-state" };
        seen.add(item.hash);
      }
      const currentDay = Math.floor(now / dayMs) === s.day;
      return { status: now < s.observedAt ? "clock-backwards" : currentDay ? "current-utc-day" : "older-utc-day",
        lastObservedUtc: new Date(s.observedAt).toISOString(),
        lastLoggedUtc: s.emittedAt < 0 ? null : new Date(s.emittedAt).toISOString(),
        observedOnRecordedUtcDay: s.responses, targetFieldHitsOnRecordedUtcDay: s.fieldHits,
        loggedOnRecordedUtcDay: s.logs, dailyLogLimit: logLimit,
        logsRemainingToday: now < s.observedAt ? null : currentDay ? logLimit - s.logs : logLimit };
    } catch (_) { return { status: "unavailable" }; }
  }
  try {
    const now = Date.now();
    if (!integer(now, 0, maxTime)) return;
    console.log(JSON.stringify({ version, report: "hongguo-local-summary", generatedUtc: new Date(now).toISOString(),
      "ad-preload-v3": preloadSummary(),
      "album-ad-settings": albumSettings(),
      requestMetadata: {
        control: summary("hongguo.diagnostic.state.v3.metadata.control", 96, 8192, now),
        ad: summary("hongguo.diagnostic.state.v3.metadata.ad", 48, 4096, now),
        background: summary("hongguo.diagnostic.state.v3.metadata.background", 48, 4096, now)
      },
      responseSchema: {
        control: summary("hongguo.diagnostic.state.v3.schema.control", 48, 4096, now),
        ad: summary("hongguo.diagnostic.state.v3.schema.ad", 24, 4096, now)
      },
      skippedDiagnosticSamples: {
        control: summary("hongguo.diagnostic.state.v3.issues.control", 24, 4096, now),
        ad: summary("hongguo.diagnostic.state.v3.issues.ad", 24, 4096, now),
        background: summary("hongguo.diagnostic.state.v3.issues.background", 24, 4096, now)
      },
      note: "Non-atomic sampled counters, not exact requests or ad counts. Navigation field names are unverified candidates. Request and schema logs are separate. Disable the diagnostic module after testing." }));
  } catch (_) {
    // Do not echo exceptions or raw state.
  } finally { $done({}); }
})();
