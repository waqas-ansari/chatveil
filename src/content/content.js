/*
 * ChatVeil – content script.
 *
 * PRIVACY DESIGN: this script never reads the page. It does not query,
 * observe or inspect any WhatsApp element, text, image or network traffic.
 * Its ONLY job is to set a few data-* attributes and one CSS variable on the
 * <html> element. All hiding is done by privacy.css, which the browser applies
 * locally. Nothing is stored except your on/off preferences, and nothing is
 * ever sent anywhere.
 *
 * scripts/audit.py enforces this in CI.
 */
"use strict";

(() => {
  const root = document.documentElement;
  const PREFIX = "data-chatveil-";
  let settings = CHATVEIL.DEFAULTS;

  function setFlag(name, on) {
    if (on) root.setAttribute(PREFIX + name, "");
    else root.removeAttribute(PREFIX + name);
  }

  function apply() {
    const on = settings.enabled;
    setFlag("on", on);
    setFlag("messages", on && settings.messages);
    setFlag("previews", on && settings.previews);
    setFlag("names", on && settings.names);
    setFlag("photos", on && settings.photos);
    setFlag("media", on && settings.media);
    setFlag("compose", on && settings.compose);
    setFlag("hover", on && settings.revealOnHover);
    setFlag("shield", settings.shield); // shield works even when blurring is off
    root.style.setProperty("--chatveil-blur", settings.strength + "px");
    applyFocus();
  }

  // Window focus is a browser-level signal; it reveals nothing about page content.
  function applyFocus() {
    const away = !document.hasFocus() || document.visibilityState === "hidden";
    setFlag("unfocused", settings.enabled && settings.unfocused && away);
  }

  window.addEventListener("blur", applyFocus);
  window.addEventListener("focus", applyFocus);
  document.addEventListener("visibilitychange", applyFocus);

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes[CHATVEIL.STORAGE_KEY]) {
      settings = CHATVEIL.sanitize(changes[CHATVEIL.STORAGE_KEY].newValue);
      apply();
    }
  });

  // Apply safe defaults synchronously (before WhatsApp paints), then the saved prefs.
  apply();
  CHATVEIL.load().then((s) => { settings = s; apply(); }).catch(() => { /* keep defaults */ });
})();
