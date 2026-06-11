const API_BASE_URL = import.meta.env.VITE_API_URL || '';

function formatApiError(data, status) {
  if (typeof data.detail === 'string') {
    return data.detail;
  }

  if (Array.isArray(data.detail)) {
    return data.detail.map((item) => item.msg).join(' ');
  }

  if (data.error) {
    return data.error;
  }

  if (status === 404) {
    return 'Service introuvable. Vérifiez la configuration VITE_API_URL.';
  }

  return 'Erreur lors de la soumission';
}

export async function submitVerification(formData) {
  const response = await fetch(`${API_BASE_URL}/api/submissions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(formData),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(formatApiError(data, response.status));
  }

  return data;
}

export async function checkHealth() {
  const response = await fetch(`${API_BASE_URL}/api/health`);

  if (!response.ok) {
    throw new Error('API indisponible');
  }

  return response.json();
}

export function getApiBaseUrl() {
  return API_BASE_URL;
}
