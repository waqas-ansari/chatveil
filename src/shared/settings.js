/*
 * ChatVeil – shared settings schema.
 * Loaded by the content script, the popup and the service worker.
 *
 * Settings live ONLY in chrome.storage.local (never storage.sync), so they
 * stay on this device and are never uploaded to any account.
 */
"use strict";

// eslint-disable-next-line no-unused-vars
const CHATVEIL = Object.freeze({
  STORAGE_KEY: "chatveil.settings",

  DEFAULTS: Object.freeze({
    enabled: true,          // master switch
    messages: true,         // message text in the open chat
    previews: true,         // last-message previews in the chat list
    names: false,           // contact / group names
    photos: true,           // profile pictures
    media: true,            // images, videos, stickers, link previews
    compose: false,         // the text you are typing
    unfocused: true,        // blur the whole page when the window loses focus
    revealOnHover: true,    // hover an item to un-blur it
    shield: false,          // panic shield: whole page blurred until turned off
    strength: 8             // blur radius in px (2–20)
  }),

  // Ordered list used to render the popup.
  TOGGLES: Object.freeze([
    { key: "messages",      label: "Messages",                 hint: "Text inside the open conversation" },
    { key: "previews",      label: "Chat list previews",       hint: "Last-message snippets in the sidebar" },
    { key: "names",         label: "Contact & group names",    hint: "Sidebar and conversation header" },
    { key: "photos",        label: "Profile photos",           hint: "Avatars everywhere" },
    { key: "media",         label: "Media",                    hint: "Photos, videos, stickers, link previews" },
    { key: "compose",       label: "Typing box",               hint: "What you are writing" },
    { key: "unfocused",     label: "Blur when window loses focus", hint: "Hides everything while you are in another app" },
    { key: "revealOnHover", label: "Reveal on hover",          hint: "Point at an item to see it" }
  ]),

  MIN_STRENGTH: 2,
  MAX_STRENGTH: 20,

  /** Merge stored values over defaults, discarding unknown keys and bad types. */
  sanitize(raw) {
    const out = { ...this.DEFAULTS };
    if (!raw || typeof raw !== "object") return out;
    for (const key of Object.keys(this.DEFAULTS)) {
      const def = this.DEFAULTS[key];
      const val = raw[key];
      if (typeof val !== typeof def) continue;
      if (typeof def === "number") {
        if (!Number.isFinite(val)) continue;
        out[key] = Math.min(this.MAX_STRENGTH, Math.max(this.MIN_STRENGTH, Math.round(val)));
      } else {
        out[key] = val;
      }
    }
    return out;
  },

  async load() {
    const stored = await chrome.storage.local.get(this.STORAGE_KEY);
    return this.sanitize(stored[this.STORAGE_KEY]);
  },

  async save(settings) {
    const clean = this.sanitize(settings);
    await chrome.storage.local.set({ [this.STORAGE_KEY]: clean });
    return clean;
  },

  async update(patch) {
    const current = await this.load();
    return this.save({ ...current, ...patch });
  }
});
