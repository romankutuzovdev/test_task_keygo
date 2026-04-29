import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import "@testing-library/jest-dom";

import InternalTasksPanel from "@/components/InternalTasksPanel";

function mockFetchResponse(status: number, payload: unknown) {
  return Promise.resolve({
    ok: status >= 200 && status < 300,
    status,
    json: async () => payload,
  } as Response);
}

describe("InternalTasksPanel", () => {
  test("validation: prevents create on invalid reason", async () => {
    const fetchMock = jest.fn(async () => mockFetchResponse(200, { tasks: [] }));
    // @ts-expect-error - jest override
    global.fetch = fetchMock;

    const user = userEvent.setup();
    render(<InternalTasksPanel bookingId="B1" />);

    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));

    await user.clear(screen.getByTestId("reason-input"));
    await user.type(screen.getByTestId("reason-input"), "  ");
    await user.click(screen.getByTestId("create-button"));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Reason must be at least 3 characters"
    );
    expect(fetchMock).toHaveBeenCalledTimes(1); // only initial GET
  });

  test("creates task and updates list", async () => {
    let createdTask: any = null;

    const fetchMock = jest.fn(async (_url: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";

      if (method === "GET") {
        return mockFetchResponse(200, { tasks: createdTask ? [createdTask] : [] });
      }

      if (method === "POST") {
        const body = init?.body ? JSON.parse(String(init.body)) : {};
        createdTask = {
          id: "t1",
          booking_id: body.booking_id,
          reason: body.reason,
          status: "active",
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
        };
        return mockFetchResponse(201, createdTask);
      }

      throw new Error(`Unexpected method: ${method}`);
    });

    // @ts-expect-error - jest override
    global.fetch = fetchMock;

    const user = userEvent.setup();
    render(<InternalTasksPanel bookingId="B2" />);

    await waitFor(() => expect(fetchMock).toHaveBeenCalled());

    await user.type(screen.getByTestId("reason-input"), "Fix water pump");
    await user.click(screen.getByTestId("create-button"));

    await waitFor(() => {
      expect(screen.getByText("Fix water pump")).toBeInTheDocument();
      expect(screen.getByText("status: active")).toBeInTheDocument();
    });
  });

  test("shows API error when create fails", async () => {
    const fetchMock = jest.fn(async (_url: string, init?: RequestInit) => {
      const method = init?.method ?? "GET";
      if (method === "GET") {
        return mockFetchResponse(200, { tasks: [] });
      }
      if (method === "POST") {
        return mockFetchResponse(500, { detail: "Failed to create internal task" });
      }
      throw new Error(`Unexpected method: ${method}`);
    });

    // @ts-expect-error - jest override
    global.fetch = fetchMock;

    const user = userEvent.setup();
    render(<InternalTasksPanel bookingId="B3" />);

    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));

    await user.type(screen.getByTestId("reason-input"), "Any reason");
    await user.click(screen.getByTestId("create-button"));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Failed to create internal task"
    );
  });
});

