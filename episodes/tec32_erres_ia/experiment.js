// Corte real de «ferrocarril» con los tokenizadores públicos de OpenAI (paquete npm js-tiktoken).
//   npm i js-tiktoken && node experiment.js > experiment.json
const { Tiktoken } = require("js-tiktoken/lite");
const { getEncodingNameForModel } = require("js-tiktoken");
const frases = { palabra: " ferrocarril", deletreada: "f e r r o c a r r i l", strawberry: "strawberry" };
const out = { gpt4o_usa: getEncodingNameForModel("gpt-4o") };
for (const n of ["o200k_base", "cl100k_base"]) {
  const e = new Tiktoken(require("js-tiktoken/ranks/" + n));
  out[n] = {};
  for (const [k, s] of Object.entries(frases)) {
    const ids = e.encode(s);
    out[n][k] = { texto: s, ids, trozos: ids.map((i) => e.decode([i]).trim()) };
  }
}
console.log(JSON.stringify(out, null, 1));
