import { continueRender, delayRender, staticFile } from "remotion";
// Fonts are served locally (public/fonts) — Playfair Display & Montserrat, SIL Open Font License.
import css from "./fontsCss";

if (typeof document !== "undefined" && !document.getElementById("doc-fonts")) {
  const el = document.createElement("style");
  el.id = "doc-fonts";
  el.textContent = css.replace(/FONTDIR\//g, staticFile("fonts/"));
  document.head.appendChild(el);
  const h = delayRender("fonts");
  Promise.all([
    document.fonts.load('900 40px "Playfair Display"'), document.fonts.load('700 40px "Playfair Display"'),
    document.fonts.load('400 40px "Montserrat"'), document.fonts.load('600 40px "Montserrat"'), document.fonts.load('800 40px "Montserrat"'),
  ]).then(() => continueRender(h)).catch(() => continueRender(h));
}
export const serif = '"Playfair Display", Georgia, serif';
export const sans = '"Montserrat", Arial, sans-serif';
export const GOLD = "#E8B84A";
export const INK = "#0B0B10";
