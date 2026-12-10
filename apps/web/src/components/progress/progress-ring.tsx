"use client";

export function ringStrokeDashoffset(percent: number, radius: number): number {
  const clamped = Math.min(100, Math.max(0, percent));
  return 2 * Math.PI * radius * (1 - clamped / 100);
}

export function ProgressRing({
  percent,
  label,
  complete = false,
  size = 96,
}: {
  percent: number;
  label: string;
  complete?: boolean;
  size?: number;
}) {
  const radius = 42;
  const clamped = Math.min(100, Math.max(0, Math.round(percent)));
  return (
    <svg
      className={`progress-ring${complete ? " complete" : ""}`}
      width={size}
      height={size}
      viewBox="0 0 100 100"
      role="progressbar"
      aria-label={label}
      aria-valuenow={clamped}
      aria-valuemin={0}
      aria-valuemax={100}
    >
      <circle className="progress-ring-track" cx="50" cy="50" r={radius} />
      <circle
        className="progress-ring-value"
        cx="50"
        cy="50"
        r={radius}
        strokeDasharray={2 * Math.PI * radius}
        strokeDashoffset={ringStrokeDashoffset(clamped, radius)}
        transform="rotate(-90 50 50)"
      />
      <text className="progress-ring-text" x="50" y="56" textAnchor="middle">
        {clamped}%
      </text>
    </svg>
  );
}
