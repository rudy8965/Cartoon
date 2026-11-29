// Photoreal render mode (branch v5/realistic): no ink lines, image-based lighting, stronger depth of field, neutral colour.
export const REALISTIC = true;
export const realistic = <T extends object>(look: T, extra: Record<string, unknown> = {}): T => (REALISTIC ? ({ ...look, ink: 0, env: 0.9, vignette: 0.45, saturation: 1.0, aperture: 0.6, ...extra } as T) : look);
