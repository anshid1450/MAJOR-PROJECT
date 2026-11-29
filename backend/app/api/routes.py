import asyncio
import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.database import get_db, SessionLocal
from backend.app.models import Assessment, CheckResult, Finding, AuditLog
from backend.app.schemas import (
    AssessmentCreateRequest, AssessmentDetailSchema, AssessmentSummarySchema,
    DashboardStatsSchema, CheckResultSchema, FindingSchema
)
from backend.app.core.config import settings
from backend.app.core.safety import (
    normalize_and_validate_url,
    TargetSafetyError,
    WebsiteNotFoundError,
    async_verify_website_active
)
from backend.app.agent.registry import APPROVED_CHECKS
from backend.app.agent.executor import (
    execute_assessment_task, get_assessment_queue, remove_assessment_queue, cancel_assessment
)
from backend.app.reporting.pdf_generator import generate_assessment_pdf
from backend.app.reporting.json_exporter import export_assessment_json

router = APIRouter(prefix="/api")

@router.post("/assessments")
async def create_assessment(req: AssessmentCreateRequest, db: Session = Depends(get_db)):
    """
    Creates and initiates a cybersecurity risk assessment.
    Enforces authorization confirmation and URL safety validation.
    """
    if not req.authorized:
        raise HTTPException(
            status_code=400,
            detail="Authorization confirmation required. You must confirm ownership or explicit authorization to scan this website."
        )

    try:
        normalized_url, hostname, port = normalize_and_validate_url(req.url)
        # Actively verify the domain exists in DNS and hosts a reachable website BEFORE creating the assessment
        _, _, resolved_ip = await async_verify_website_active(
            target_url=normalized_url,
            hostname=hostname,
            port=port,
            allow_local=req.allow_local_scope
        )
    except TargetSafetyError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"No website found with this name: {str(e)}")

    valid_profiles = ["quick", "standard", "extended", "vulnerability_full"]
    profile = req.profile.lower() if req.profile.lower() in valid_profiles else "standard"

    assessment = Assessment(
        target_url=normalized_url,
        hostname=hostname,
        ip_address=resolved_ip,
        profile=profile,
        authorized=True,
        active_tests_approved=req.active_tests_approved,
        allow_local_scope=req.allow_local_scope,
        status="queued"
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)


    # Spawn asynchronous assessment background task
    asyncio.create_task(execute_assessment_task(assessment.id, SessionLocal))

    return {
        "id": assessment.id,
        "target_url": assessment.target_url,
        "hostname": assessment.hostname,
        "profile": assessment.profile,
        "status": assessment.status,
        "created_at": assessment.created_at
    }


@router.get("/assessments", response_model=List[AssessmentSummarySchema])
def list_assessments(
    skip: int = 0,
    limit: int = 50,
    search: Optional[str] = None,
    profile: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Lists past assessments with search and filtering."""
    q = db.query(Assessment)
    if search:
        q = q.filter(Assessment.hostname.ilike(f"%{search}%"))
    if profile:
        q = q.filter(Assessment.profile == profile)
    
    assessments = q.order_by(Assessment.created_at.desc()).offset(skip).limit(limit).all()
    return assessments


@router.get("/assessments/{assessment_id}")
def get_assessment(assessment_id: str, db: Session = Depends(get_db)):
    """Returns detailed assessment findings, check logs, and AI analysis."""
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    findings = db.query(Finding).filter(Finding.assessment_id == assessment_id).all()
    check_results = db.query(CheckResult).filter(CheckResult.assessment_id == assessment_id).all()

    findings_data = []
    for f in findings:
        refs = []
        try:
            refs = json.loads(f.references_json) if f.references_json else []
        except Exception:
            pass
        findings_data.append({
            "id": f.id,
            "check_id": f.check_id,
            "title": f.title,
            "description": f.description,
            "severity": f.severity,
            "confidence": f.confidence,
            "impact": f.impact,
            "likelihood": f.likelihood,
            "affected_component": f.affected_component,
            "remediation": f.remediation,
            "verification_steps": f.verification_steps,
            "references": refs,
            "raw_evidence": f.raw_evidence,
            "first_detected": f.first_detected
        })

    checks_data = []
    for c in check_results:
        checks_data.append({
            "id": c.id,
            "check_id": c.check_id,
            "check_name": c.check_name,
            "status": c.status,
            "execution_time_ms": c.execution_time_ms,
            "details": c.details,
            "evidence_json": c.evidence_json
        })

    return {
        "id": assessment.id,
        "target_url": assessment.target_url,
        "hostname": assessment.hostname,
        "ip_address": assessment.ip_address,
        "profile": assessment.profile,
        "status": assessment.status,
        "posture_score": assessment.posture_score,
        "score_rating": assessment.score_rating,
        "total_checks": assessment.total_checks,
        "passed_checks": assessment.passed_checks,
        "warning_checks": assessment.warning_checks,
        "failed_checks": assessment.failed_checks,
        "critical_findings_count": assessment.critical_findings_count,
        "high_findings_count": assessment.high_findings_count,
        "medium_findings_count": assessment.medium_findings_count,
        "low_findings_count": assessment.low_findings_count,
        "info_findings_count": assessment.info_findings_count,
        "start_time": assessment.start_time,
        "end_time": assessment.end_time,
        "duration_seconds": assessment.duration_seconds,
        "authorized": assessment.authorized,
        "active_tests_approved": getattr(assessment, "active_tests_approved", False),
        "allow_local_scope": getattr(assessment, "allow_local_scope", False),
        "ai_summary": assessment.ai_summary,

        "business_impact": assessment.business_impact,
        "remediation_summary": assessment.remediation_summary,
        "executive_roadmap": assessment.executive_roadmap,
        "error_message": assessment.error_message,
        "created_at": assessment.created_at,
        "check_results": checks_data,
        "findings": findings_data
    }


@router.get("/assessments/{assessment_id}/stream")
async def stream_assessment_progress(assessment_id: str, db: Session = Depends(get_db)):
    """Server-Sent Events (SSE) live progress stream."""
    queue = get_assessment_queue(assessment_id)

    async def event_generator():
        try:
            # Yield initial keep-alive ping
            yield "event: ping\ndata: {}\n\n"

            # Check if assessment is already completed, failed, or cancelled
            assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
            if assessment:
                if assessment.status in ("completed", "completed_with_errors"):
                    yield f"data: {json.dumps({'event': 'completed', 'data': {'status': assessment.status, 'assessment_id': assessment_id}})}\n\n"
                    return
                elif assessment.status == "failed":
                    yield f"data: {json.dumps({'event': 'error', 'data': {'error': assessment.error_message or 'Assessment failed'}})}\n\n"
                    return
                elif assessment.status == "cancelled":
                    yield f"data: {json.dumps({'event': 'error', 'data': {'error': 'Assessment was cancelled'}})}\n\n"
                    return

            while True:
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=10.0)
                    yield f"data: {msg}\n\n"
                    try:
                        parsed = json.loads(msg)
                        if parsed.get("event") in ("completed", "error"):
                            break
                    except Exception:
                        pass
                except asyncio.TimeoutError:
                    # Periodically verify database state to prevent hanging if event was missed
                    db.expire_all()
                    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
                    if assessment:
                        if assessment.status in ("completed", "completed_with_errors"):
                            yield f"data: {json.dumps({'event': 'completed', 'data': {'status': assessment.status, 'assessment_id': assessment_id}})}\n\n"
                            break
                        elif assessment.status == "failed":
                            yield f"data: {json.dumps({'event': 'error', 'data': {'error': assessment.error_message or 'Assessment failed'}})}\n\n"
                            break
                        elif assessment.status == "cancelled":
                            yield f"data: {json.dumps({'event': 'error', 'data': {'error': 'Assessment was cancelled'}})}\n\n"
                            break
                    yield "event: ping\ndata: {}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            remove_assessment_queue(assessment_id, queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/assessments/{assessment_id}/cancel")
def cancel_running_assessment(assessment_id: str, db: Session = Depends(get_db)):
    """Cancels an active assessment in progress."""
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    cancel_assessment(assessment_id)
    if assessment.status in ("queued", "validating", "running", "analyzing"):
        assessment.status = "cancelled"
        db.commit()

    return {"message": "Cancellation signal dispatched", "id": assessment_id}


@router.delete("/assessments/{assessment_id}")
def delete_assessment(assessment_id: str, db: Session = Depends(get_db)):
    """Deletes an assessment and its associated findings from history."""
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")

    db.delete(assessment)
    db.commit()
    return {"message": "Assessment deleted successfully", "id": assessment_id}


@router.get("/assessments/{assessment_id}/pdf")
def download_pdf_report(assessment_id: str, db: Session = Depends(get_db)):
    """Generates and downloads a complete PDF security assessment report."""
    data = get_assessment(assessment_id, db)
    pdf_bytes = generate_assessment_pdf(data)
    filename = f"CyberSentinel_Report_{data['hostname']}_{assessment_id[:8]}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


@router.get("/assessments/{assessment_id}/json")
def download_json_report(assessment_id: str, db: Session = Depends(get_db)):
    """Exports assessment data in structured JSON format."""
    data = get_assessment(assessment_id, db)
    json_str = export_assessment_json(data)
    filename = f"cybersentinel_export_{data['hostname']}_{assessment_id[:8]}.json"

    return Response(
        content=json_str,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


@router.get("/stats", response_model=DashboardStatsSchema)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Calculates real stored statistics for the dashboard overview."""
    total_assessments = db.query(Assessment).count()
    total_findings = db.query(Finding).count()
    crit_high = db.query(Finding).filter(Finding.severity.in_(["critical", "high"])).count()
    
    unique_hosts = db.query(func.count(func.distinct(Assessment.hostname))).scalar() or 0
    avg_score = db.query(func.avg(Assessment.posture_score)).scalar() or 100.0

    recent = db.query(Assessment).order_by(Assessment.created_at.desc()).limit(5).all()

    # Severity distribution
    crit = db.query(Finding).filter(Finding.severity == "critical").count()
    high = db.query(Finding).filter(Finding.severity == "high").count()
    med = db.query(Finding).filter(Finding.severity == "medium").count()
    low = db.query(Finding).filter(Finding.severity == "low").count()
    info = db.query(Finding).filter(Finding.severity == "informational").count()

    # Check status distribution
    passed = db.query(CheckResult).filter(CheckResult.status == "passed").count()
    warning = db.query(CheckResult).filter(CheckResult.status == "warning").count()
    failed = db.query(CheckResult).filter(CheckResult.status.in_(["failed", "error"])).count()

    return {
        "total_assessments": total_assessments,
        "total_findings": total_findings,
        "critical_and_high_findings": crit_high,
        "unique_websites_assessed": unique_hosts,
        "average_posture_score": round(float(avg_score), 1),
        "recent_assessments": recent,
        "severity_distribution": {
            "Critical": crit,
            "High": high,
            "Medium": med,
            "Low": low,
            "Informational": info
        },
        "check_status_distribution": {
            "Passed": passed,
            "Warning": warning,
            "Failed": failed
        }
    }


@router.get("/checks")
def list_approved_checks():
    """Returns the metadata of all 12 registered and approved security checks."""
    return [chk.to_dict() for chk in APPROVED_CHECKS.values()]


@router.get("/settings")
def get_runtime_settings():
    """Returns current environment and configuration status."""
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "llm_provider": settings.LLM_PROVIDER,
        "has_gemini_key": bool(settings.GEMINI_API_KEY),
        "has_openai_key": bool(settings.OPENAI_API_KEY),
        "max_concurrent_checks": settings.MAX_CONCURRENT_CHECKS,
        "default_timeout_seconds": settings.DEFAULT_TIMEOUT_SECONDS,
        "allow_local_targets": settings.ALLOW_LOCAL_TARGETS
    }
