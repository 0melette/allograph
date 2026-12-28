"use strict";

const byId = (id) => document.getElementById(id);
const sample = byId("sample");
const preset = byId("preset");
if (matchMedia("(max-width: 740px)").matches) byId("size").defaultValue = 26;
const axes = [
  ["SPED", "Writing speed", 0, 100],
  ["JOIN", "Joining", 0, 100],
  ["PENW", "Nib width", 0, 100],
  ["SLNT", "Slant", -10, 10],
  ["BASE", "Baseline variation", 0, 100],
  ["SPAC", "Spacing", 0, 100],
  ["NEAT", "Neatness", 0, 100],
];
const presets = {
  default:  [40, 50, 50, 0, 30, 50, 50],
  obsidian: [32, 50, 54, 0, 20, 57, 64],
  careful:  [15, 20, 25, 1,  7, 58, 85],
  quick:    [82, 85, 48, 6, 70, 28, 22],
  fine:     [30, 50,  0, 0, 25, 50, 60],
  heavy:    [40, 50,100, 0, 30, 50, 50],
};
const examples = {
  note: sample.defaultValue,
  repeats: "nnnnnnnnnnnn   aaaaaaaaaaaa\nbanana banana banana\nminimum   tomorrow   123123123",
  joins: "the different handwriting all\ner   of   ow   tt   es\nA letter of thanks, a shower of leaves.",
};

for (const [tag, name, min, max] of axes) {
  const control = document.createElement("div");
  control.innerHTML = `
    <label for="${tag}">${name} <output id="${tag}Value" for="${tag}"></output></label>
    <input id="${tag}" type="range" min="${min}" max="${max}">`;
  byId("axes").append(control);
}

function renderText() {
  byId("v2").textContent = byId("v3").textContent = sample.value;
}

function applyStyle() {
  const size = byId("size").value + "px";
  document.documentElement.style.setProperty("--size", size);
  byId("px").value = size;
  document.body.classList.toggle("ruled", byId("ruled").checked);
  byId("older").hidden = !byId("showV2").checked;

  const variations = axes.map(([tag]) => {
    const value = byId(tag).value;
    byId(tag + "Value").value = value;
    return `"${tag}" ${value}`;
  }).join(", ");
  sample.style.fontVariationSettings = variations;

  const join = byId("JOIN").valueAsNumber;
  const liga = byId("liga").checked;
  const calt = Number(byId("calt").checked);
  const kern = Number(byId("kern").checked);
  // JOIN moves outlines continuously. The preview switches ligatures in steps.
  const features = (standard, optional) =>
    `"calt" ${calt}, "liga" ${+standard}, "dlig" ${+optional}, "kern" ${kern}`;
  const v4Features = features(liga && join >= 30, liga && join >= 70);
  for (const area of document.querySelectorAll(".writing")) {
    area.style.fontFeatureSettings = area === sample ? v4Features : features(liga, false);
    area.style.fontKerning = kern ? "normal" : "none";
  }
  byId("css").textContent = `font-family: "Allograph V4", sans-serif;
font-variation-settings: ${variations};
font-feature-settings: ${v4Features};
font-kerning: ${sample.style.fontKerning};`;
}

function applyPreset() {
  axes.forEach(([tag], i) => { byId(tag).value = presets[preset.value][i]; });
  applyStyle();
}

sample.addEventListener("input", () => {
  byId("example").value = "custom";
  renderText();
});
byId("example").addEventListener("change", (event) => {
  sample.value = examples[event.target.value];
  renderText();
});
byId("axes").addEventListener("input", () => {
  preset.value = "custom";
  applyStyle();
});
preset.addEventListener("change", applyPreset);
for (const input of document.querySelectorAll('input[type="checkbox"], #size')) {
  input.addEventListener("input", applyStyle);
}
byId("reset").addEventListener("click", () => {
  preset.value = "default";
  for (const id of ["calt", "liga", "kern"]) byId(id).checked = true;
  byId("size").value = byId("size").defaultValue;
  applyPreset();
});

byId("copy").addEventListener("click", async () => {
  const css = byId("css");
  try {
    await navigator.clipboard.writeText(css.textContent);
    byId("copy").textContent = "Copied";
    byId("status").textContent = "CSS copied";
    setTimeout(() => { byId("copy").textContent = "Copy CSS"; }, 1600);
  } catch {
    byId("settings").open = true;
    css.focus();
    window.getSelection().selectAllChildren(css);
    byId("status").textContent = "CSS selected. Copy the highlighted text.";
  }
});

renderText();
applyPreset();
Promise.all([2, 3, 4].map(v => document.fonts.load(`36px "Allograph V${v}"`)))
  .then(results => { byId("error").hidden = results.every(faces => faces.length); })
  .catch(() => { byId("error").hidden = false; });
