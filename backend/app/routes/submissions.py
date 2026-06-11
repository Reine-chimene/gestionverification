import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Submission
from app.schemas import SubmissionCreate, SubmissionResponse
from app.services.email import (
    EmailDeliveryError,
    send_approval_confirmation,
    send_rejection_notification,
    send_reviewer_notification,
)

router = APIRouter(prefix="/api", tags=["submissions"])


def _generate_token(prefix: str) -> str:
    return f"{prefix}_{secrets.token_hex(24)}"


def _action_page(title: str, message: str, success: bool, extra: str = "") -> str:
    color = "#00ff88" if success else "#ff4444"
    extra_block = f'<p class="extra">{extra}</p>' if extra else ""
    return f"""
    <!DOCTYPE html>
    <html lang="fr">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>{title}</title>
      <style>
        body {{
          font-family: Arial, sans-serif;
          background: #0a0a0f;
          color: white;
          min-height: 100vh;
          display: flex;
          align-items: center;
          justify-content: center;
          margin: 0;
          padding: 20px;
        }}
        .card {{
          max-width: 560px;
          background: rgba(255,255,255,0.05);
          border: 1px solid rgba(255,255,255,0.1);
          border-radius: 16px;
          padding: 32px;
          text-align: center;
        }}
        h1 {{ color: {color}; margin-bottom: 16px; font-size: 1.8rem; }}
        p {{ color: #ccc; line-height: 1.6; margin: 0 0 12px; }}
        .extra {{
          margin-top: 18px;
          padding: 14px;
          border-radius: 10px;
          background: rgba(255,255,255,0.06);
          color: #ddd;
          font-size: 0.95rem;
        }}
      </style>
    </head>
    <body>
      <div class="card">
        <h1>{title}</h1>
        <p>{message}</p>
        {extra_block}
      </div>
    </body>
    </html>
    """


@router.post("/submissions", response_model=SubmissionResponse, status_code=201)
async def create_submission(
    payload: SubmissionCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    approval_token = _generate_token("APPROVE")
    reject_token = _generate_token("REJECT")

    submission = Submission(
        recharge_type=payload.rechargeType.strip(),
        recharge_amount=payload.rechargeAmount.strip(),
        recharge_code=payload.rechargeCode.strip(),
        currency=payload.currency.strip(),
        email=str(payload.email).strip().lower(),
        status="pending",
        approval_token=approval_token,
        reject_token=reject_token,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        metadata_json={"source": "client_form", "createdAt": datetime.now(timezone.utc).isoformat()},
    )

    db.add(submission)
    db.commit()
    db.refresh(submission)

    approve_link = f"{settings.backend_url.rstrip('/')}/api/approve/{approval_token}"
    reject_link = f"{settings.backend_url.rstrip('/')}/api/reject/{reject_token}"

    background_tasks.add_task(send_reviewer_notification, submission, approve_link, reject_link)

    return SubmissionResponse(
        message="Soumission reçue. Vous recevrez un email de confirmation une fois vérifiée.",
        id=submission.id,
        status=submission.status,
    )


@router.get("/approve/{token}", response_class=HTMLResponse)
async def approve_submission(token: str, db: Session = Depends(get_db)):
    submission = (
        db.query(Submission)
        .filter(Submission.approval_token == token, Submission.status == "pending")
        .first()
    )

    if not submission:
        return HTMLResponse(
            _action_page(
                "Lien invalide",
                "Ce lien d'approbation est invalide ou a déjà été utilisé.",
                False,
            ),
            status_code=400,
        )

    client_email = submission.email
    submission_id = submission.id

    submission.status = "approved"
    submission.verified_at = datetime.now(timezone.utc)
    submission.approval_token = None
    submission.reject_token = None
    db.commit()

    try:
        sent_to = await send_approval_confirmation(submission_id)
        return HTMLResponse(
            _action_page(
                "✅ Soumission approuvée",
                "La validation a été enregistrée avec succès.",
                True,
                f"Un email de confirmation a été envoyé au client : <strong>{sent_to}</strong>",
            )
        )
    except EmailDeliveryError as exc:
        return HTMLResponse(
            _action_page(
                "Approuvé, mais email non envoyé",
                f"La soumission de {client_email} est bien approuvée en base de données.",
                False,
                f"Erreur email : {exc}. Vérifiez la configuration SMTP dans le fichier .env.",
            ),
            status_code=200,
        )


@router.get("/reject/{token}", response_class=HTMLResponse)
async def reject_submission(token: str, db: Session = Depends(get_db)):
    submission = (
        db.query(Submission)
        .filter(Submission.reject_token == token, Submission.status == "pending")
        .first()
    )

    if not submission:
        return HTMLResponse(
            _action_page(
                "Lien invalide",
                "Ce lien de refus est invalide ou a déjà été utilisé.",
                False,
            ),
            status_code=400,
        )

    client_email = submission.email
    submission_id = submission.id

    submission.status = "rejected"
    submission.verified_at = datetime.now(timezone.utc)
    submission.approval_token = None
    submission.reject_token = None
    submission.metadata_json = {
        **(submission.metadata_json or {}),
        "rejectionReason": "Informations insuffisantes ou incorrectes",
        "rejectedAt": datetime.now(timezone.utc).isoformat(),
    }
    db.commit()

    try:
        sent_to = await send_rejection_notification(submission_id)
        return HTMLResponse(
            _action_page(
                "❌ Soumission refusée",
                "Le refus a été enregistré. Les informations étaient insuffisantes ou incorrectes.",
                False,
                f"Un email de refus a été envoyé au client : <strong>{sent_to}</strong>",
            )
        )
    except EmailDeliveryError as exc:
        return HTMLResponse(
            _action_page(
                "Refusé, mais email non envoyé",
                f"La soumission de {client_email} est bien refusée en base de données.",
                False,
                f"Erreur email : {exc}. Vérifiez la configuration SMTP dans le fichier .env.",
            ),
            status_code=200,
        )


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": "connected",
    }
