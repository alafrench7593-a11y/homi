import { interpolate, Easing, spring } from 'remotion';
export const FPS = 60;
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1); // courbe « Keynote »
export const fadeIn = (t: number, at: number, d = 0.4) => interpolate(t, [at, at + d], [0, 1], { ...clamp, easing: ease });
export const fadeOut = (t: number, at: number, d = 0.4) => interpolate(t, [at, at + d], [1, 0], { ...clamp, easing: ease });
export const window_ = (t: number, a: number, b: number, d = 0.4) => Math.min(fadeIn(t, a, d), fadeOut(t, b - d, d));
export const pop = (frame: number, atSec: number, fps = FPS) =>
  spring({ frame: frame - atSec * fps, fps, config: { damping: 14, stiffness: 140, mass: 0.7 } });
