export const PLOT_WIDTH = 600;
export const PLOT_HEIGHT = 260;
export const PLOT_DOMAIN_X: readonly [number, number] = [-5, 5];
export const PLOT_DOMAIN_Y: readonly [number, number] = [0, 25];

const PAD_X = 50;
const PAD_TOP = 20;
const PAD_BOTTOM = 40;

export function parabolaY(minimumX: number, x: number): number {
  return (x - minimumX) ** 2;
}

export function toPlotSvgX(x: number): number {
  const [minX, maxX] = PLOT_DOMAIN_X;
  const clamped = Math.min(maxX, Math.max(minX, x));
  return PAD_X + ((clamped - minX) / (maxX - minX)) * (PLOT_WIDTH - 2 * PAD_X);
}

export function toPlotSvgY(y: number): number {
  const [minY, maxY] = PLOT_DOMAIN_Y;
  const clamped = Math.min(maxY, Math.max(minY, y));
  const plotHeight = PLOT_HEIGHT - PAD_TOP - PAD_BOTTOM;
  return PAD_TOP + (1 - (clamped - minY) / (maxY - minY)) * plotHeight;
}

export interface PlotSvgPoint {
  x: number;
  y: number;
  svgX: number;
  svgY: number;
}

/** Sampled parabola points for `minimumX`, mapped into plot SVG coordinates. */
export function parabolaPoints(minimumX: number, samples = 41): PlotSvgPoint[] {
  const [minX, maxX] = PLOT_DOMAIN_X;
  const points: PlotSvgPoint[] = [];
  for (let index = 0; index < samples; index += 1) {
    const x = minX + (index / (samples - 1)) * (maxX - minX);
    const y = parabolaY(minimumX, x);
    points.push({ x, y, svgX: toPlotSvgX(x), svgY: toPlotSvgY(y) });
  }
  return points;
}

export function plotPoint(minimumX: number, x: number): PlotSvgPoint {
  return {
    x,
    y: parabolaY(minimumX, x),
    svgX: toPlotSvgX(x),
    svgY: toPlotSvgY(parabolaY(minimumX, x)),
  };
}

/** One gradient-descent step on y = (x - a)^2 with the given learning rate. */
export function descentStep(x: number, minimumX: number, rate = 0.5): number {
  return x - rate * (x - minimumX);
}
