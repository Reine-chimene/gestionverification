import { useMemo, useState } from 'react';
import { submitVerification } from '../api/client';

const RECHARGE_TYPES = [
  { value: 'neosurf', label: 'NEOSURF' },
  { value: 'pcs', label: 'PCS' },
  { value: 'transcash', label: 'TRANSCASH' },
  { value: 'paysafecard', label: 'PAYSAFECARD' },
  { value: 'googleplay', label: 'GOOGLE PLAY' },
  { value: 'steam', label: 'STEAM' },
  { value: 'flexepin', label: 'FLEXEPIN' },
  { value: 'cashlib', label: 'CASHLIB' },
  { value: 'netflix', label: 'NETFLIX' },
  { value: 'amazon', label: 'AMAZON' },
];

const CURRENCIES = [
  { value: 'eur', label: 'EURO (€)' },
  { value: 'usd', label: 'Dollar ($)' },
  { value: 'chf', label: 'FRANC SUISSE (CHF)' },
  { value: 'sek', label: 'COURONNE (SEK)' },
  { value: 'dkk', label: 'COURONNE (DKK)' },
];

const initialForm = {
  rechargeType: '',
  rechargeAmount: '',
  currency: '',
  code1: '',
  code2: '',
  code3: '',
  code4: '',
  email: '',
};

function validateForm(formData) {
  if (!formData.rechargeType || !formData.rechargeAmount || !formData.currency || !formData.email) {
    return 'Veuillez remplir tous les champs obligatoires.';
  }

  if (!formData.rechargeCode) {
    return 'Veuillez saisir au moins un code de recharge.';
  }

  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(formData.email)) {
    return 'Veuillez saisir une adresse email valide.';
  }

  if (Number.isNaN(Number(formData.rechargeAmount.replace(',', '.')))) {
    return 'Le montant doit être un nombre valide.';
  }

  return null;
}

export default function VerificationForm() {
  const [form, setForm] = useState(initialForm);
  const [message, setMessage] = useState(null);
  const [loading, setLoading] = useState(false);

  const rechargeCode = useMemo(
    () => [form.code1, form.code2, form.code3, form.code4].map((code) => code.trim()).filter(Boolean).join('\n'),
    [form.code1, form.code2, form.code3, form.code4]
  );

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setMessage(null);

    const payload = {
      rechargeType: form.rechargeType,
      rechargeAmount: form.rechargeAmount.trim(),
      rechargeCode,
      currency: form.currency,
      email: form.email.trim(),
    };

    const validationError = validateForm({ ...payload, rechargeCode });
    if (validationError) {
      setMessage({ type: 'error', text: validationError });
      return;
    }

    setLoading(true);

    try {
      const response = await submitVerification(payload);
      setMessage({
        type: 'success',
        text: response.message || 'Soumission envoyée. Vous recevrez un email après vérification.',
      });
      setForm(initialForm);
    } catch (error) {
      setMessage({
        type: 'error',
        text: error.message || 'Erreur de connexion. Réessayez dans quelques instants.',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="card form-card">
      <h2>Formulaire de vérification</h2>
      <p className="form-help">
        Remplissez vos informations. Elles seront transmises par email pour contrôle avant validation.
      </p>

      <form onSubmit={handleSubmit} className="verification-form">
        <label>
          Type de recharge *
          <select
            value={form.rechargeType}
            onChange={(event) => updateField('rechargeType', event.target.value)}
            required
          >
            <option value="">Sélectionner...</option>
            {RECHARGE_TYPES.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <label>
          Montant de la recharge *
          <input
            type="text"
            inputMode="decimal"
            placeholder="Ex: 50"
            value={form.rechargeAmount}
            onChange={(event) => updateField('rechargeAmount', event.target.value)}
            required
          />
        </label>

        <label>
          Devise *
          <select
            value={form.currency}
            onChange={(event) => updateField('currency', event.target.value)}
            required
          >
            <option value="">Sélectionner...</option>
            {CURRENCIES.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>

        <fieldset>
          <legend>Codes de recharge *</legend>
          {[1, 2, 3, 4].map((index) => (
            <input
              key={index}
              type="text"
              placeholder={`Code ${index}${index === 1 ? ' (obligatoire)' : ''}`}
              value={form[`code${index}`]}
              onChange={(event) => updateField(`code${index}`, event.target.value)}
              required={index === 1}
            />
          ))}
        </fieldset>

        <label>
          Votre email *
          <input
            type="email"
            placeholder="votre@email.com"
            value={form.email}
            onChange={(event) => updateField('email', event.target.value)}
            required
          />
        </label>

        <button type="submit" className="submit-btn" disabled={loading}>
          {loading ? 'Envoi en cours...' : 'Envoyer pour vérification'}
        </button>
      </form>

      {message && <div className={`message ${message.type}`}>{message.text}</div>}
    </section>
  );
}
