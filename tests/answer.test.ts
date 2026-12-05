import { describe, expect, it } from "vitest";
import { splitAnswer } from "@/lib/answer";

describe("splitAnswer", () => {
  it("turns [n] markers into citation parts in order", () => {
    expect(splitAnswer("We chose Clerk [1] over NextAuth [2].")).toEqual([
      { type: "text", text: "We chose Clerk " },
      { type: "cite", number: 1 },
      { type: "text", text: " over NextAuth " },
      { type: "cite", number: 2 },
      { type: "text", text: "." },
    ]);
  });
  it("returns plain text untouched", () => {
    expect(splitAnswer("no sources")).toEqual([{ type: "text", text: "no sources" }]);
  });
  it("handles an answer that is only a citation", () => {
    expect(splitAnswer("[3]")).toEqual([{ type: "cite", number: 3 }]);
  });
});
