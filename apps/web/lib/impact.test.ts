import { describe, expect, it } from "vitest";
import { impactColor, impactLabel } from "./impact";

describe("impact metadata", () => {
  it("maps every level to a colour class and label", () => {
    for (const level of ["low", "medium", "high"] as const) {
      expect(impactColor[level]).toMatch(/^bg-/);
      expect(impactLabel[level]).toBeTruthy();
    }
  });
});
