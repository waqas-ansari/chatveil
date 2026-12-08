/*
 * ChatVeil – service worker.
 * Handles keyboard shortcuts only. No network, no tabs access, no page access.
 */
"use strict";

importScripts("../shared/settings.js");

chrome.commands.onCommand.addListener(async (command) => {
  const s = await CHATVEIL.load();
  if (command === "toggle-privacy") {
    await CHATVEIL.update({ enabled: !s.enabled });
  } else if (command === "toggle-shield") {
    await CHATVEIL.update({ shield: !s.shield });
  }
});

chrome.runtime.onInstalled.addListener(async () => {
  // Write sanitized defaults (keeps existing prefs, drops obsolete keys).
  await CHATVEIL.save(await CHATVEIL.load());
});
