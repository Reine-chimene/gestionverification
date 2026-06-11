import { useEffect, useState } from 'react';
import { checkHealth, getApiBaseUrl } from '../api/client';

export default function ServiceStatus() {
  const [status, setStatus] = useState('checking');

  useEffect(() => {
    checkHealth()
      .then(() => setStatus('online'))
      .catch(() => setStatus('offline'));
  }, []);

  if (status === 'checking') {
    return null;
  }

  if (status === 'online') {
    return (
      <p className="service-status online">Service de vérification disponible</p>
    );
  }

  return (
    <div className="service-status offline">
      <strong>Service temporairement indisponible</strong>
      <p>
        Le formulaire est affiché, mais l&apos;API ne répond pas encore.
        {getApiBaseUrl()
          ? ` URL configurée : ${getApiBaseUrl()}`
          : ' Configurez VITE_API_URL lors du build pour la production.'}
      </p>
    </div>
  );
}
