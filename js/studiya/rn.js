/* RNNoise neyron tarmog‘ini yuklaydi. WASM taqiqlangan brauzerda null qaytadi, dsp.js spektral usulga o‘tadi. */
import create from "./vendor/rnnoise.js";
import b64 from "./vendor/rnnoise-wasm.js";
export async function loadRN() {
  try {
    const m = await create({ wasmBinary: Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)) });
    return m;
  } catch (e) { console.warn("RNNoise yuklanmadi", e); return null; }
}
