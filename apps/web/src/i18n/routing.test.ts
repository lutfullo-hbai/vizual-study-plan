import { describe, expect, it } from "vitest";
import { routing } from "./routing";
import uz from "../messages/uz.json";
import ru from "../messages/ru.json";
import en from "../messages/en.json";

function keysOf(value: unknown, prefix = ""): string[] {
  if (typeof value !== "object" || value === null) {
    return [prefix];
  }
  return Object.entries(value).flatMap(([key, nested]) =>
    keysOf(nested, prefix ? `${prefix}.${key}` : key),
  );
}

describe("i18n routing", () => {
  it("supports uz, ru and en with uz as default", () => {
    expect([...routing.locales]).toEqual(["uz", "ru", "en"]);
    expect(routing.defaultLocale).toBe("uz");
  });

  it("keeps message keys in parity across locales", () => {
    const uzKeys = keysOf(uz);
    expect(keysOf(ru)).toEqual(uzKeys);
    expect(keysOf(en)).toEqual(uzKeys);
  });
});
