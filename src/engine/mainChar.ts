// Tokoh utama RH Cartoon Studio: pria berkemeja kotak-kotak merah-navy-putih, lengan digulung,
// celana gelap, sepatu cokelat, rambut hitam pendek, kulit sawo matang (referensi: assets/karakter-utama.jpg).
import type { ToonSpec } from "./draw";
export const SKIN = { a: "#c98a5e", b: "#b87a50", c: "#d9a074", d: "#a46a44", e: "#e0b088" };
export const MAIN: ToonSpec = {
  hat: "none", coat: "#c4283a", plaid: ["#1c2a52", "#f4f0ea"], hair: "#16110e", hairTop: true,
  skin: SKIN.a, pants: "#26211f", shoe: "#5a4030", height: 1.0,
};
// penyesuaian untuk tokoh lain: warna kulit beragam, celana gelap dan sepatu cokelat senada
export const adapt = (s: ToonSpec, skin: string, extra: Partial<ToonSpec> = {}): ToonSpec => ({ pants: "#2a2a30", shoe: "#4a3626", ...s, skin, ...extra });
