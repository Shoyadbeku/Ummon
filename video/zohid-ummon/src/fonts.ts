import { continueRender, delayRender, staticFile } from "remotion";
import faces from "./fontfaces.json";

/**
 * Shriftlar lokal (public/fonts) — render paytida tarmoq kerak emas.
 * Manba: Google Fonts (SIL Open Font License 1.1).
 */
type Face = { family: string; style: string; weight: string; file: string; range: string };

if (typeof document !== "undefined") {
  const handle = delayRender("Lokal shriftlarni yuklash");
  Promise.all(
    (faces as Face[]).map((fc) => {
      const ff = new FontFace(fc.family, `url(${staticFile(`fonts/${fc.file}`)}) format('woff2')`, {
        style: fc.style,
        weight: fc.weight,
        unicodeRange: fc.range,
        display: "block",
      });
      document.fonts.add(ff);
      return ff.load();
    })
  )
    .then(() => continueRender(handle))
    .catch((err) => {
      console.error(err);
      continueRender(handle);
    });
}

export const DISPLAY = "'Oswald', sans-serif";
export const SERIF = "'Playfair Display', serif";
export const HAND = "'Caveat', cursive";
export const SANS = "'Inter', sans-serif";

export const GOLD = "#F4C45A";
export const RED = "#FF3B3B";
export const OCEAN = "#5FD3FF";
