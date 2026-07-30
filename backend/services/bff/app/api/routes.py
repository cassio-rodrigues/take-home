from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from ..auth import create_access_token, require_auth
from ..config import settings

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class EditDraftRequest(BaseModel):
    content: str


class ConnectAccountRequest(BaseModel):
    account_email: str


class SimulateEmailRequest(BaseModel):
    account_email: str
    from_address: str
    subject: str
    body: str


class UpdateSettingsRequest(BaseModel):
    auto_reply_enabled: bool | None = None
    approval_required: bool | None = None
    business_hours: dict | None = None
    daily_limit: int | None = None
    llm_provider: str | None = None


class UpdatePromptTemplateRequest(BaseModel):
    classification: str


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/auth/login")
def login(payload: LoginRequest) -> dict:
    if payload.username != settings.jwt_demo_username or payload.password != settings.jwt_demo_password:
        raise HTTPException(status_code=401, detail="invalid credentials")
    return {"access_token": create_access_token(payload.username), "token_type": "bearer"}


async def _proxy(request: Request, method: str, url: str, **kwargs) -> dict:
    client = request.app.state.http
    response = await client.request(method, url, **kwargs)
    if response.status_code >= 400:
        raise HTTPException(status_code=response.status_code, detail=response.text)
    return response.json()


@router.get("/conversations", dependencies=[Depends(require_auth)])
async def list_conversations(request: Request):
    return await _proxy(request, "GET", f"{settings.projection_state_url}/conversations")


@router.get("/conversations/{conversation_id}", dependencies=[Depends(require_auth)])
async def get_conversation(conversation_id: str, request: Request):
    return await _proxy(request, "GET", f"{settings.projection_state_url}/conversations/{conversation_id}")


@router.get("/drafts/{draft_id}", dependencies=[Depends(require_auth)])
async def get_draft(draft_id: str, request: Request):
    return await _proxy(request, "GET", f"{settings.draft_generator_url}/drafts/{draft_id}")


@router.patch("/drafts/{draft_id}", dependencies=[Depends(require_auth)])
async def edit_draft(draft_id: str, payload: EditDraftRequest, request: Request):
    return await _proxy(
        request, "PATCH", f"{settings.draft_generator_url}/drafts/{draft_id}", json=payload.model_dump()
    )


@router.post("/drafts/{draft_id}/send", dependencies=[Depends(require_auth)])
async def send_draft(draft_id: str, request: Request):
    return await _proxy(request, "POST", f"{settings.draft_generator_url}/drafts/{draft_id}/send")


@router.get("/settings", dependencies=[Depends(require_auth)])
async def get_settings(request: Request):
    return await _proxy(request, "GET", f"{settings.automation_service_url}/settings")


@router.put("/settings", dependencies=[Depends(require_auth)])
async def update_settings(payload: UpdateSettingsRequest, request: Request):
    return await _proxy(
        request,
        "PUT",
        f"{settings.automation_service_url}/settings",
        json=payload.model_dump(exclude_unset=True),
    )


@router.get("/classification/prompt-template", dependencies=[Depends(require_auth)])
async def get_prompt_template(request: Request):
    return await _proxy(request, "GET", f"{settings.interest_classification_url}/prompt-template")


@router.put("/classification/prompt-template", dependencies=[Depends(require_auth)])
async def update_prompt_template(payload: UpdatePromptTemplateRequest, request: Request):
    return await _proxy(
        request,
        "PUT",
        f"{settings.interest_classification_url}/prompt-template",
        json=payload.model_dump(),
    )


@router.get("/accounts", dependencies=[Depends(require_auth)])
async def list_accounts(request: Request):
    return await _proxy(request, "GET", f"{settings.gmail_integration_url}/accounts")


@router.post("/accounts/connect", dependencies=[Depends(require_auth)])
async def connect_account(payload: ConnectAccountRequest, request: Request):
    return await _proxy(
        request, "POST", f"{settings.gmail_integration_url}/accounts/connect", json=payload.model_dump()
    )


@router.post("/accounts/simulate-email", dependencies=[Depends(require_auth)])
async def simulate_email(payload: SimulateEmailRequest, request: Request):
    return await _proxy(
        request, "POST", f"{settings.gmail_integration_url}/webhook/gmail/simulate", json=payload.model_dump()
    )


@router.get("/dead-letters", dependencies=[Depends(require_auth)])
async def list_dead_letters(request: Request):
    return await _proxy(request, "GET", f"{settings.failure_management_url}/dead-letters")


@router.post("/dead-letters/{dead_letter_id}/retry", dependencies=[Depends(require_auth)])
async def retry_dead_letter(dead_letter_id: str, request: Request):
    return await _proxy(request, "POST", f"{settings.failure_management_url}/dead-letters/{dead_letter_id}/retry")
