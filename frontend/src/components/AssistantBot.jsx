import { useMemo, useState } from 'react';

const FAQ = [
  {
    question: 'Comment fonctionne la vérification ?',
    answer:
      'Vous remplissez le formulaire, puis un email de contrôle est envoyé. Une fois validé, vous recevez une confirmation.',
  },
  {
    question: 'Combien de codes puis-je envoyer ?',
    answer: 'Vous pouvez saisir jusqu’à 4 codes. Au minimum, le premier code est obligatoire.',
  },
  {
    question: 'Quand recevrai-je une réponse ?',
    answer: 'Dès que la vérification est terminée, un email de confirmation ou de refus vous est envoyé.',
  },
  {
    question: 'Quelles informations sont vérifiées ?',
    answer: 'Le type de recharge, le montant, la devise, les codes et votre adresse email.',
  },
];

export default function AssistantBot() {
  const [open, setOpen] = useState(false);
  const [activeQuestion, setActiveQuestion] = useState(FAQ[0].question);

  const activeAnswer = useMemo(
    () => FAQ.find((item) => item.question === activeQuestion)?.answer ?? '',
    [activeQuestion]
  );

  return (
    <div className={`assistant-bot ${open ? 'open' : ''}`}>
      <button
        type="button"
        className="assistant-toggle"
        onClick={() => setOpen((current) => !current)}
        aria-expanded={open}
        aria-label="Ouvrir l'assistant VYGC"
      >
        {open ? '×' : '?'}
      </button>

      {open && (
        <div className="assistant-panel">
          <div className="assistant-header">
            <strong>Assistant VYGC</strong>
            <span>Je vous guide pas à pas</span>
          </div>

          <div className="assistant-steps">
            <p>1. Choisissez le type de recharge</p>
            <p>2. Indiquez le montant et la devise</p>
            <p>3. Saisissez vos codes</p>
            <p>4. Validez pour lancer la vérification email</p>
          </div>

          <div className="assistant-faq">
            {FAQ.map((item) => (
              <button
                key={item.question}
                type="button"
                className={item.question === activeQuestion ? 'active' : ''}
                onClick={() => setActiveQuestion(item.question)}
              >
                {item.question}
              </button>
            ))}
          </div>

          <p className="assistant-answer">{activeAnswer}</p>
        </div>
      )}
    </div>
  );
}
