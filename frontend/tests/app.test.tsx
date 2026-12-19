import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "../src/app/App";

describe("application shell", () => {
  it("renders the product heading and dashboard placeholder", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { name: "Paytm Merchant Intelligence" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "Your business overview" }),
    ).toBeInTheDocument();
  });
});
