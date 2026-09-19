const API_URL =
  process.env.NEXT_PUBLIC_API_URL ??
  "http://localhost:8000";

export type GetToken = () => Promise<string | null>;

export async function apiFetch<T>(
  endpoint: string,
  options?: RequestInit & { getToken?: GetToken },
): Promise<T> {
  const { getToken, headers, ...rest } = options ?? {};

  const authHeaders: Record<string, string> = {};

  if (getToken) {
    const token = await getToken();
    if (token) {
      authHeaders["Authorization"] = `Bearer ${token}`;
    }
  }

  const response = await fetch(
    `${API_URL}${endpoint}`,
    {
      ...rest,
      headers: {
        "Content-Type": "application/json",
        ...authHeaders,
        ...(headers ?? {}),
      },
    },
  );

  if (!response.ok) {
    let detail = "Request failed";

    try {
      const error = await response.json();

      if (typeof error.detail === "string") {
        detail = error.detail;
      } else if (Array.isArray(error.detail)) {
        // Pydantic 422 validation errors
        detail = error.detail
          .map((e: any) => `${e.loc?.join(".")}: ${e.msg}`)
          .join("; ");
      } else if (error.detail) {
        detail = JSON.stringify(error.detail);
      }
    } catch {
      // response body wasn't JSON
    }

    throw new Error(detail);
  }

  // 204 No Content — return empty object cast to T
  if (response.status === 204) {
    return {} as T;
  }

  return response.json();
}