import { describe, expect, it } from "vitest";
import { buttonClassName } from "./button";
import { cardClassName } from "./card";

describe("buttonClassName", () => {
  it("defaults to primary md", () => {
    expect(buttonClassName()).toBe("btn btn-primary btn-md");
  });

  it("applies variant, size and custom class", () => {
    expect(
      buttonClassName({ variant: "ghost", size: "lg", className: "extra" }),
    ).toBe("btn btn-ghost btn-lg extra");
  });

  it("falls back for unknown runtime values", () => {
    expect(
      buttonClassName({ variant: "danger" as never, size: "xl" as never }),
    ).toBe("btn btn-primary btn-md");
  });
});

describe("cardClassName", () => {
  it("always includes the base class", () => {
    expect(cardClassName()).toBe("ui-card");
    expect(cardClassName("phase-card")).toBe("ui-card phase-card");
  });
});
