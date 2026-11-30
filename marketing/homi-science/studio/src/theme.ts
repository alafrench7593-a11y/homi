// HOMI_APP_COMPONENTS — jetons repris de src/theme/tokens.ts (thème clair par défaut de l'app HOMI).
import '@fontsource/manrope/500.css';
import '@fontsource/manrope/600.css';
import '@fontsource/manrope/700.css';
import '@fontsource/space-grotesk/600.css';
import '@fontsource/space-grotesk/700.css';
import '@fontsource/instrument-serif/400-italic.css';

export const C = {
  background: '#F2DDD8', gradient: ['#FAEADF', '#F2DDD8', '#EBD0C8'],
  surface: 'rgba(255,250,246,0.62)', surfaceAlt: 'rgba(255,250,246,0.42)', border: 'rgba(255,255,255,0.78)',
  text: '#3A2621', textMuted: '#6A5049', primary: '#804F3C', primaryText: '#FFFFFF',
  accent: '#E6BE96', accentSoft: 'rgba(230,190,150,0.38)', lavender: '#784F5F', gold: '#80532A',
  success: '#236643', danger: '#A92C2C', dangerSoft: '#FDE1E1', lavenderInk: '#7A5CE0',
  primaryGradient: ['#9C6650', '#87533F', '#764533'], nacre: ['#E2AE78', '#CB8A72', '#A9697A'],
};
export const F = {
  title: '"Space Grotesk", sans-serif', body: '"Manrope", sans-serif', serif: '"Instrument Serif", serif',
};
export const glass = (radius = 24, depth = 1): React.CSSProperties => ({
  background: C.surface, border: `1.5px solid ${C.border}`, borderRadius: radius,
  boxShadow: depth === 1 ? '0 6px 16px rgba(107,63,46,0.06)' : depth === 2 ? '0 12px 28px rgba(107,63,46,0.09)' : '0 16px 36px rgba(107,63,46,0.16)',
  backdropFilter: 'blur(16px)',
});
