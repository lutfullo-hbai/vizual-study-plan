"use client";

import { useId } from "react";
import type { SliderControl } from "@/lib/scenes/controls";

export function SliderControlView({
  control,
  value,
  onChange,
}: {
  control: SliderControl;
  value: number;
  onChange: (value: number) => void;
}) {
  const inputId = useId();
  const displayValue = control.unit
    ? `${value} ${control.unit}`
    : String(value);

  return (
    <div className="slider-control">
      <label htmlFor={inputId}>
        <span>{control.label}</span>
        <output htmlFor={inputId}>{displayValue}</output>
      </label>
      <input
        id={inputId}
        type="range"
        min={control.min}
        max={control.max}
        step={control.step ?? 1}
        value={value}
        aria-valuetext={displayValue}
        onChange={(event) => onChange(Number(event.target.value))}
      />
      <div className="slider-bounds" aria-hidden="true">
        <span>{control.min}</span>
        <span>{control.max}</span>
      </div>
    </div>
  );
}
