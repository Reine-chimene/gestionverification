import VerificationForm from './components/VerificationForm';
import AssistantBot from './components/AssistantBot';
import ServiceStatus from './components/ServiceStatus';

export default function App() {
  return (
    <div className="app-shell">
      <main className="layout">
        <section className="hero">
          <p className="eyebrow">Service de vérification</p>
          <h1>VYGC</h1>
          <p className="subtitle">
            Soumettez vos informations de recharge. Un email de vérification sera envoyé avant validation finale.
          </p>
        </section>

        <ServiceStatus />
        <VerificationForm />
      </main>

      <AssistantBot />
    </div>
  );
}
