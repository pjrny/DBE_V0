import { fireEvent, render, screen, within } from "@testing-library/react";
import { beforeEach, describe, expect, it } from "vitest";
import { App } from "./App";

describe("Discovery Workbench", async () => {
  beforeEach(() => window.history.replaceState(null, "", "/?surface=discovery"));

  it.each(["discovery", "records"])("traces the W23 result from the %s view", (view) => {
    window.history.replaceState(null, "", "/?surface=" + view);
    render(<App/>);
    const details = screen.getByText("W23 · Checked circuit preparation").closest("details")!;
    details.open = true;
    expect(within(details).getByRole("link", { name: "Primary circuit listing" }))
      .toHaveAttribute("href", "https://arxiv.org/html/2611.18504v2#A4.SS4.SSS1");
    expect(within(details).getByRole("link", { name: "Download checked decision" }))
      .toHaveAttribute("download", "V9_W23_CHECKED_DECISION.json");
  });

  it("opens the new surface with explicit illustrative and evidence boundaries", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    expect(screen.getByRole("heading", { name: "Find the next useful connection." })).toBeInTheDocument();
    expect(screen.getByText("Source papers are real. These campaign inputs are illustrative.")).toBeInTheDocument();
    expect(screen.getByText("Scientific transfer status: UNKNOWN")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Read", exact: true }));
    fireEvent.click(screen.getByRole("button", { name: "Knowledge universe · V8" }));
    expect(await screen.findByText("Dimensions Beyond Energy Scarcity")).toBeInTheDocument();
  });

  it("filters discovery run records and retains the archived trial's limits", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    const section = screen.getByText("Discovery runs and methodological lessons").closest("details")!;
    section.open = true;
    expect(within(section).getByText("10 of 10 run records")).toBeInTheDocument();
    fireEvent.change(within(section).getByLabelText("Run record status"), { target: { value: "AWAITING_ARTIFACTS" } });
    expect(within(section).getByText("0 of 10 run records")).toBeInTheDocument();
    fireEvent.change(within(section).getByLabelText("Run record status"), { target: { value: "RECORDED_DEVELOPMENT_RECEIPT" } });
    fireEvent.change(within(section).getByLabelText("Search discovery runs"), { target: { value: "DBE-SHADOW-001" } });
    expect(within(section).getByText("1 of 10 run records")).toBeInTheDocument();
    const trial = within(section).getByText(/Open mathematics and physics — Trial 001/).closest("details")!;
    trial.open = true;
    expect(within(trial).getByText(/Standalone exposed development fixtures/)).toBeInTheDocument();
    expect(within(trial).getByRole("link", { name: /original output: dbe_shadow_trial_results.json/ })).toHaveAttribute("href", "https://github.com/pjrny/DBE_V0/blob/219ed1820c20ab9d4b3fabe080cb5f05a10eaaef/docs/SDBES/research/trials/DBE-SHADOW-001/dbe_shadow_trial_results.json");
  });

  it("updates preview policy and shareable URL without promoting evidence", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    fireEvent.change(screen.getByRole("slider", { name: /Campaign budget/ }), { target: { value: "240" } });
    fireEvent.change(screen.getByRole("slider", { name: /Audit breadth before a simplification trial/ }), { target: { value: "12" } });
    fireEvent.click(screen.getByRole("button", { name: /Simplify with a way back/ }));
    const inspector = screen.getByRole("region", { name: "Simplify with a way back" });
    expect(within(inspector).getByText("Simplify")).toBeInTheDocument();
    expect(within(inspector).getByText("Scientific transfer status: UNKNOWN")).toBeInTheDocument();
    expect(new URLSearchParams(window.location.search).get("v9audits")).toBe("12");
    fireEvent.click(screen.getByRole("button", { name: "Reset preview" }));
    expect(screen.getByRole("slider", { name: /Audit breadth before a simplification trial/ })).toHaveValue("20");
  });

  it("restores URL state on browser navigation and contains unknown selections", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    window.history.pushState(null, "", "/?surface=discovery&v9budget=45&v9route=missing");
    fireEvent.popState(window);
    expect(screen.getByRole("slider", { name: /Campaign budget/ })).toHaveValue("45");
    expect(screen.getByRole("region", { name: "Respond to stalled searches" })).toBeInTheDocument();
  });

  it("keeps an independent route available when another route fails", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    fireEvent.change(screen.getByLabelText("Premise B in route 1"), { target: { value: "FALSE" } });
    fireEvent.change(screen.getByLabelText("Independent route 2"), { target: { value: "TRUE" } });
    const graph = screen.getByLabelText("Illustrative derivation with AND premises and OR routes");
    expect(within(graph).getByText("Route 1: FALSE")).toBeInTheDocument();
    expect(within(graph).getByText("TRUE", { exact: true })).toBeInTheDocument();
  });

  it("explains the zero-slope affine case with accessible persistent values", async () => {
    render(<App/>);
    await screen.findByRole("heading", { name: "Find the next useful connection." });
    fireEvent.change(screen.getByRole("slider", { name: /Control leverage D/ }), { target: { value: "0" } });
    expect(screen.getByText("No control leverage")).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /Frozen-input affine response/ })).toHaveAccessibleName(/next belief 0.75/);
  });
});
