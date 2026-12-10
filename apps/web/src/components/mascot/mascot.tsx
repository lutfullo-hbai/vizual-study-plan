"use client";

export type MascotMood = "idle" | "happy" | "thinking";

export function Mascot({
  mood = "idle",
  message,
  size = 96,
}: {
  mood?: MascotMood;
  message?: string;
  size?: number;
}) {
  return (
    <span className={`mascot mood-${mood}`}>
      <svg
        className="mascot-svg"
        width={size}
        height={size}
        viewBox="0 0 100 100"
        role={message ? "img" : undefined}
        aria-label={message}
        aria-hidden={!message}
        focusable="false"
      >
        {/* antenna */}
        <line className="mascot-line" x1="50" y1="18" x2="50" y2="8" />
        <circle className="mascot-antenna-dot" cx="50" cy="7" r="4" />
        {/* arms */}
        <g className="mascot-arm mascot-arm-left">
          <path className="mascot-line" d="M22 58 L10 68" fill="none" />
        </g>
        <g className="mascot-arm mascot-arm-right">
          <path className="mascot-line" d="M78 58 L90 48" fill="none" />
        </g>
        {/* body */}
        <rect
          className="mascot-body"
          x="22"
          y="18"
          width="56"
          height="52"
          rx="16"
        />
        {/* face */}
        <g className="mascot-eyes">
          <ellipse cx="40" cy="40" rx="4" ry="6" />
          <ellipse cx="60" cy="40" rx="4" ry="6" />
        </g>
        {mood === "happy" ? (
          <path className="mascot-line" d="M40 54 Q50 64 60 54" fill="none" />
        ) : mood === "thinking" ? (
          <circle className="mascot-line" cx="50" cy="58" r="3" fill="none" />
        ) : (
          <path className="mascot-line" d="M43 58 L57 58" fill="none" />
        )}
        <circle className="mascot-cheek" cx="32" cy="52" r="4" />
        <circle className="mascot-cheek" cx="68" cy="52" r="4" />
        {/* feet */}
        <line className="mascot-line" x1="40" y1="70" x2="40" y2="80" />
        <line className="mascot-line" x1="60" y1="70" x2="60" y2="80" />
      </svg>
      {message ? <span className="mascot-message">{message}</span> : null}
    </span>
  );
}
