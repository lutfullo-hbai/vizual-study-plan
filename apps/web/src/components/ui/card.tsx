import type { HTMLAttributes } from "react";

export function cardClassName(className?: string): string {
  return ["ui-card", className].filter(Boolean).join(" ");
}

export type CardProps = HTMLAttributes<HTMLDivElement>;

export function Card({ className, ...props }: CardProps) {
  return <div className={cardClassName(className)} {...props} />;
}
