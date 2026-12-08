/* ChatVeil – popup. Only reads/writes the extension's own preferences. */
"use strict";

(async () => {
  const $ = (id) => document.getElementById(id);
  const fieldset = $("toggles");
  const enabled = $("enabled");
  const strength = $("strength");
  const strengthValue = $("strength-value");
  const shield = $("shield");

  // Build toggles from the schema (createElement/textContent only – no innerHTML).
  for (const t of CHATVEIL.TOGGLES) {
    const label = document.createElement("label");
    label.className = "row";

    const text = document.createElement("span");
    text.className = "text";
    const title = document.createElement("span");
    title.textContent = t.label;
    const hint = document.createElement("small");
    hint.textContent = t.hint;
    text.append(title, hint);

    const input = document.createElement("input");
    input.type = "checkbox";
    input.id = t.key;
    input.dataset.key = t.key;

    label.append(text, input);
    fieldset.append(label);
  }

  function render(s) {
    enabled.checked = s.enabled;
    document.body.classList.toggle("off", !s.enabled);
    for (const t of CHATVEIL.TOGGLES) $(t.key).checked = s[t.key];
    strength.value = String(s.strength);
    strengthValue.textContent = s.strength + "px";
    shield.textContent = s.shield ? "Turn off panic shield" : "Panic shield";
    shield.setAttribute("aria-pressed", String(s.shield));
  }

  render(await CHATVEIL.load());

  enabled.addEventListener("change", () => CHATVEIL.update({ enabled: enabled.checked }));
  fieldset.addEventListener("change", (e) => {
    const key = e.target.dataset.key;
    if (key) CHATVEIL.update({ [key]: e.target.checked });
  });
  strength.addEventListener("input", () => {
    strengthValue.textContent = strength.value + "px";
    CHATVEIL.update({ strength: Number(strength.value) });
  });
  shield.addEventListener("click", async () => {
    const s = await CHATVEIL.load();
    CHATVEIL.update({ shield: !s.shield });
  });

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area === "local" && changes[CHATVEIL.STORAGE_KEY]) {
      render(CHATVEIL.sanitize(changes[CHATVEIL.STORAGE_KEY].newValue));
    }
  });
})();
