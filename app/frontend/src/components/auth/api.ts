const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

type LoginPayload = {
  /** Username or email – UI can send either in this field */
  identifier: string;
  password: string;
};

type SignupPayload = {
  username: string;
  email: string;
  password: string;
};

/** Message shown when backend is unreachable */
export const BACKEND_UNREACHABLE_MSG =
  'Cannot reach the server. Start the backend with: cd app/backend && python main.py';

async function request<T = unknown>(
  path: string,
  body: object
): Promise<{ ok: boolean; status: number; data: T }> {
  const url = `${API_URL}${path}`;
  let response: Response;
  try {
    response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
  } catch (err) {
    console.error('Auth API request failed:', err);
    throw new Error(BACKEND_UNREACHABLE_MSG);
  }

  let data: T;
  const contentType = response.headers.get('content-type');
  try {
    data = contentType?.includes('application/json')
      ? await response.json()
      : (({ message: 'Invalid response from server' } as unknown) as T);
  } catch {
    data = ({ message: 'Invalid response from server' } as unknown) as T;
  }
  return { ok: response.ok, status: response.status, data };
}

export const authApi = {
  login: async ({ identifier, password }: LoginPayload) => {
    return request<{ access_token?: string; user?: { id: number; username: string; email: string }; message?: string }>(
      '/auth/login',
      { username: identifier, password }
    );
  },

  signup: async (payload: SignupPayload) => {
    return request<{ message?: string }>('/auth/signup', payload);
  },
};
