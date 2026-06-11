import logging
import uuid
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.config import settings
from app.database import SessionLocal
from app.models import Submission

logger = logging.getLogger(__name__)


class EmailDeliveryError(Exception):
    pass


def _is_email_configured() -> bool:
    return bool(settings.smtp_user and settings.smtp_pass)


def _reviewer_email() -> str:
    return settings.reviewer_email or settings.smtp_user


async def _send_email(to: str, subject: str, html: str) -> None:
    if not _is_email_configured():
        raise EmailDeliveryError("SMTP non configuré (SMTP_USER / SMTP_PASS manquants)")

    message = MIMEMultipart("alternative")
    message["From"] = settings.smtp_user
    message["To"] = to
    message["Subject"] = subject
    message.attach(MIMEText(html, "html", "utf-8"))

    try:
        await aiosmtplib.send(
            message,
            recipients=[to],
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            start_tls=True,
            username=settings.smtp_user,
            password=settings.smtp_pass,
        )
        logger.info("Email envoyé avec succès vers %s — sujet: %s", to, subject)
    except Exception as exc:
        logger.exception("Échec envoi email vers %s", to)
        raise EmailDeliveryError(f"Impossible d'envoyer l'email vers {to}") from exc


def _get_submission(submission_id: uuid.UUID) -> Submission | None:
    db = SessionLocal()
    try:
        return db.query(Submission).filter(Submission.id == submission_id).first()
    finally:
        db.close()


async def send_reviewer_notification(submission: Submission, approve_link: str, reject_link: str) -> None:
    html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
      <meta charset="UTF-8">
      <style>
        body {{ font-family: Arial, sans-serif; background: #0a0a0f; color: #fff; padding: 20px; margin: 0; }}
        .container {{ max-width: 620px; margin: 0 auto; background: rgba(255,255,255,0.05); border-radius: 12px; padding: 24px; border: 1px solid rgba(255,255,255,0.1); }}
        .header {{ font-size: 1.5rem; font-weight: bold; color: #00d4ff; margin-bottom: 20px; text-align: center; }}
        .field {{ display: flex; justify-content: space-between; margin: 10px 0; font-size: 1rem; gap: 16px; }}
        .label {{ color: #aaa; min-width: 120px; }}
        .value {{ font-family: monospace; font-weight: bold; color: #00ffcc; text-align: right; word-break: break-all; }}
        .actions {{ display: flex; gap: 12px; margin-top: 28px; flex-wrap: wrap; }}
        .btn {{
          flex: 1;
          min-width: 180px;
          padding: 18px 20px;
          border-radius: 10px;
          text-decoration: none;
          font-weight: bold;
          text-align: center;
          font-size: 1rem;
          display: inline-block;
        }}
        .btn-approve {{ background: linear-gradient(135deg, #00ff88, #00cc66); color: #000; }}
        .btn-reject {{ background: linear-gradient(135deg, #ff4444, #cc0000); color: #fff; }}
        .footer {{ text-align: center; margin-top: 24px; color: #666; font-size: 0.85rem; line-height: 1.5; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header">Nouvelle demande de vérification</div>
        <div class="field"><span class="label">Type :</span><span class="value">{submission.recharge_type.upper()}</span></div>
        <div class="field"><span class="label">Montant :</span><span class="value">{submission.recharge_amount}</span></div>
        <div class="field"><span class="label">Codes :</span><span class="value">{submission.recharge_code.replace(chr(10), '<br>')}</span></div>
        <div class="field"><span class="label">Devise :</span><span class="value">{submission.currency.upper()}</span></div>
        <div class="field"><span class="label">Email client :</span><span class="value">{submission.email}</span></div>
        <div class="field"><span class="label">ID :</span><span class="value">{submission.id}</span></div>
        <div class="actions">
          <a href="{approve_link}" class="btn btn-approve">✅ APPROUVER</a>
          <a href="{reject_link}" class="btn btn-reject">❌ REFUSER</a>
        </div>
        <div class="footer">
          Cliquez sur <strong>APPROUVER</strong> pour valider le client (email de confirmation automatique).<br>
          Cliquez sur <strong>REFUSER</strong> si les informations sont insuffisantes ou incorrectes (email de refus automatique).
        </div>
      </div>
    </body>
    </html>
    """

    await _send_email(
        _reviewer_email(),
        f"Nouvelle soumission - {submission.recharge_type.upper()} - Action requise",
        html,
    )


async def send_approval_confirmation(submission_id: uuid.UUID) -> str:
    submission = _get_submission(submission_id)
    if not submission:
        raise EmailDeliveryError("Soumission introuvable pour l'envoi de confirmation")

    verified_at = submission.verified_at.strftime("%d/%m/%Y à %H:%M") if submission.verified_at else "—"
    codes_html = submission.recharge_code.replace("\n", "<br>")

    html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
      <meta charset="UTF-8">
      <style>
        body {{ font-family: Arial, sans-serif; background: #0a0a0f; color: #fff; padding: 20px; margin: 0; }}
        .container {{ max-width: 600px; margin: 0 auto; background: rgba(255,255,255,0.05); border-radius: 12px; padding: 28px; border: 1px solid rgba(255,255,255,0.1); }}
        .header {{ color: #00ff88; font-size: 1.6rem; text-align: center; margin-bottom: 8px; font-weight: bold; }}
        .badge {{ display: inline-block; background: rgba(0,255,136,0.15); color: #00ff88; padding: 8px 16px; border-radius: 999px; font-weight: bold; margin: 12px 0 20px; }}
        .field {{ margin: 14px 0; padding: 12px; background: rgba(255,255,255,0.03); border-radius: 8px; }}
        .label {{ color: #888; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }}
        .value {{ font-family: monospace; color: #00ffcc; margin-top: 6px; font-size: 1.05rem; word-break: break-all; }}
        .footer {{ text-align: center; margin-top: 28px; color: #666; font-size: 0.85rem; line-height: 1.6; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header">✅ Vérification approuvée</div>
        <div style="text-align:center;">
          <span class="badge">Votre demande a été validée</span>
        </div>
        <p style="text-align:center;color:#ccc;">Bonjour, votre soumission VYGC a été vérifiée et approuvée avec succès.</p>
        <div class="field"><div class="label">Type de recharge</div><div class="value">{submission.recharge_type.upper()}</div></div>
        <div class="field"><div class="label">Montant</div><div class="value">{submission.recharge_amount}</div></div>
        <div class="field"><div class="label">Devise</div><div class="value">{submission.currency.upper()}</div></div>
        <div class="field"><div class="label">Codes validés</div><div class="value">{codes_html}</div></div>
        <div class="field"><div class="label">Date de validation</div><div class="value">{verified_at}</div></div>
        <p class="footer">
          Merci d'avoir utilisé le service VYGC.<br>
          Conservez cet email comme confirmation.
        </p>
      </div>
    </body>
    </html>
    """

    await _send_email(
        submission.email,
        "✅ VYGC - Votre vérification a été approuvée",
        html,
    )
    return submission.email


async def send_rejection_notification(submission_id: uuid.UUID) -> str:
    submission = _get_submission(submission_id)
    if not submission:
        raise EmailDeliveryError("Soumission introuvable pour l'envoi de refus")

    verified_at = submission.verified_at.strftime("%d/%m/%Y à %H:%M") if submission.verified_at else "—"

    html = f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
      <meta charset="UTF-8">
      <style>
        body {{ font-family: Arial, sans-serif; background: #0a0a0f; color: #fff; padding: 20px; margin: 0; }}
        .container {{ max-width: 600px; margin: 0 auto; background: rgba(255,255,255,0.05); border-radius: 12px; padding: 28px; border: 1px solid rgba(255,255,255,0.1); }}
        .header {{ color: #ff4444; font-size: 1.6rem; text-align: center; margin-bottom: 8px; font-weight: bold; }}
        .badge {{ display: inline-block; background: rgba(255,68,68,0.15); color: #ff6b6b; padding: 8px 16px; border-radius: 999px; font-weight: bold; margin: 12px 0 20px; }}
        .reason {{
          background: rgba(255,68,68,0.08);
          border: 1px solid rgba(255,68,68,0.25);
          border-radius: 10px;
          padding: 16px;
          margin: 18px 0;
          color: #ffb4b4;
          line-height: 1.6;
        }}
        .field {{ margin: 14px 0; padding: 12px; background: rgba(255,255,255,0.03); border-radius: 8px; }}
        .label {{ color: #888; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }}
        .value {{ font-family: monospace; color: #ff9f9f; margin-top: 6px; font-size: 1.05rem; }}
        .footer {{ text-align: center; margin-top: 28px; color: #666; font-size: 0.85rem; line-height: 1.6; }}
      </style>
    </head>
    <body>
      <div class="container">
        <div class="header">❌ Demande refusée</div>
        <div style="text-align:center;">
          <span class="badge">Vérification non validée</span>
        </div>
        <p style="text-align:center;color:#ccc;">
          Bonjour, après contrôle de votre soumission VYGC, nous n'avons pas pu valider votre demande.
        </p>
        <div class="reason">
          <strong>Motif :</strong> les informations transmises sont insuffisantes ou incorrectes
          (type de recharge, montant, codes ou coordonnées invalides).
        </div>
        <div class="field"><div class="label">Type de recharge</div><div class="value">{submission.recharge_type.upper()}</div></div>
        <div class="field"><div class="label">Montant indiqué</div><div class="value">{submission.recharge_amount}</div></div>
        <div class="field"><div class="label">Devise</div><div class="value">{submission.currency.upper()}</div></div>
        <div class="field"><div class="label">Date du contrôle</div><div class="value">{verified_at}</div></div>
        <p class="footer">
          Veuillez vérifier vos informations et soumettre une nouvelle demande avec des données correctes.<br>
          Contactez le support si vous pensez qu'il s'agit d'une erreur.
        </p>
      </div>
    </body>
    </html>
    """

    await _send_email(
        submission.email,
        "❌ VYGC - Votre demande n'a pas pu être validée",
        html,
    )
    return submission.email
