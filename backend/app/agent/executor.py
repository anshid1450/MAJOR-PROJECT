import asyncio
import time
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.safety import (
    resolve_and_verify_hostname,
    async_resolve_and_verify_hostname,
    async_verify_website_active,
    WebsiteNotFoundError,
    TargetSafetyError
)
from backend.app.core.network import safe_fetch
from backend.app.models import Assessment, CheckResult, Finding, AuditLog
from backend.app.agent.planner import plan_assessment
from backend.app.agent.scoring import calculate_posture_score
from backend.app.agent.ai_analysis import analyze_assessment_findings

# Global event broadcaster for live SSE progress
event_queues: Dict[str, List[asyncio.Queue]] = {}
cancellation_flags: Dict[str, asyncio.Event] = {}

def get_assessment_queue(assessment_id: str) -> asyncio.Queue:
    """Subscribes an SSE listener to assessment progress events."""
    q = asyncio.Queue()
    if assessment_id not in event_queues:
        event_queues[assessment_id] = []
    event_queues[assessment_id].append(q)
    return q

def remove_assessment_queue(assessment_id: str, q: asyncio.Queue):
    """Unsubscribes an SSE listener."""
    if assessment_id in event_queues and q in event_queues[assessment_id]:
        event_queues[assessment_id].remove(q)
        if not event_queues[assessment_id]:
            del event_queues[assessment_id]

async def broadcast_event(assessment_id: str, event_type: str, data: Dict[str, Any]):
    """Broadcasts a real-time event to all connected listeners."""
    msg = json.dumps({"event": event_type, "timestamp": datetime.utcnow().isoformat(), "data": data})
    if assessment_id in event_queues:
        for q in list(event_queues[assessment_id]):
            try:
                await q.put(msg)
            except Exception:
                pass

def cancel_assessment(assessment_id: str):
    """Signals cancellation to an active assessment task."""
    if assessment_id in cancellation_flags:
        cancellation_flags[assessment_id].set()


async def execute_assessment_task(assessment_id: str, db_factory):
    """
    Main asynchronous agent runner. Executes checks concurrently with safety boundaries,
    collects evidence, performs scoring & AI correlation, and saves results.
    """
    cancel_evt = asyncio.Event()
    cancellation_flags[assessment_id] = cancel_evt

    # Small delay to ensure client SSE connection is established
    await asyncio.sleep(0.35)

    db: Session = db_factory()
    try:
        assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if not assessment:
            return

        target_url = assessment.target_url
        hostname = assessment.hostname
        profile = assessment.profile
        allow_local = bool(getattr(assessment, "allow_local_scope", False) or settings.ALLOW_LOCAL_TARGETS)
        active_approved = bool(getattr(assessment, "active_tests_approved", False))

        import urllib.parse
        parsed_target = urllib.parse.urlparse(target_url)
        target_port = parsed_target.port or (443 if parsed_target.scheme == "https" else 80)

        # 1. Stage: Validating Target & SSRF Protection
        assessment.status = "validating"
        db.commit()
        await broadcast_event(assessment_id, "stage_change", {
            "stage": "Validating target and DNS resolution",
            "progress_percent": 10,
            "message": f"Verifying DNS resolution and SSRF defense boundaries for {hostname} (Local Scope: {allow_local})..."
        })

        try:
            # Actively verify the domain exists in DNS and hosts a live, reachable website
            _, _, primary_ip = await async_verify_website_active(
                target_url=target_url,
                hostname=hostname,
                port=target_port,
                allow_local=allow_local
            )
            assessment.ip_address = primary_ip
            db.commit()

            # Record initial audit entry
            db.add(AuditLog(
                assessment_id=assessment_id,
                event_type="SCOPE_VALIDATED",
                message=f"Target {hostname} resolved to {assessment.ip_address} and verified active. Scope check PASSED. Active tests approved: {active_approved}."
            ))
            db.commit()
        except Exception as e:
            assessment.status = "failed"
            assessment.error_message = str(e)
            assessment.posture_score = None
            assessment.score_rating = "Assessment Incomplete"
            assessment.ai_summary = f"Assessment aborted: {str(e)}"
            assessment.end_time = datetime.utcnow()
            db.commit()
            await broadcast_event(assessment_id, "error", {"error": str(e)})
            return

        # 2. Stage: Assessment Planning
        plan = plan_assessment(target_url, hostname, profile, active_tests_approved=active_approved)
        assessment.total_checks = len(plan.checks)
        db.commit()

        # Audit plan creation
        db.add(AuditLog(
            assessment_id=assessment_id,
            event_type="PLAN_GENERATED",
            message=f"Agent planned {len(plan.checks)} approved checks for profile '{profile.upper()}'."
        ))
        db.commit()

        await broadcast_event(assessment_id, "plan_created", {
            "total_checks": len(plan.checks),
            "checks": [c.name for c in plan.checks],
            "rationale": plan.rationale,
            "stages": plan.stages
        })

        # 3. Stage: Running Security Checks concurrently
        assessment.status = "running"
        db.commit()
        await broadcast_event(assessment_id, "stage_change", {
            "stage": "Running authorized security checks",
            "progress_percent": 25,
            "message": f"Executing {len(plan.checks)} approved checks concurrently with concurrency limit {settings.MAX_CONCURRENT_CHECKS}..."
        })

        semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_CHECKS)
        start_time_perf = time.perf_counter()

        all_findings: List[Dict[str, Any]] = []
        completed_checks_count = 0
        passed_checks_count = 0
        warning_checks_count = 0
        failed_checks_count = 0

        async def run_single_check(chk):
            nonlocal completed_checks_count, passed_checks_count, warning_checks_count, failed_checks_count
            if cancel_evt.is_set():
                return None

            async with semaphore:
                if cancel_evt.is_set():
                    return None

                await broadcast_event(assessment_id, "check_started", {
                    "check_id": chk.check_id,
                    "name": chk.name,
                    "category": chk.category
                })

                t_start = time.perf_counter()
                status = "passed"
                evidence = {}
                findings_list = []

                ctx = {
                    "total_planned": len(plan.checks),
                    "completed_checks": completed_checks_count,
                    "failed_checks": failed_checks_count,
                    "reachable": True,
                    "allow_local": allow_local,
                    "active_tests_approved": active_approved
                }

                try:
                    if chk.is_context_dependent:
                        status, evidence, findings_list = await asyncio.wait_for(
                            chk.runner(target_url, hostname, target_port, ctx),
                            timeout=chk.timeout
                        )
                    else:
                        status, evidence, findings_list = await asyncio.wait_for(
                            chk.runner(target_url, hostname, target_port),
                            timeout=chk.timeout
                        )
                except asyncio.TimeoutError:
                    status = "error"
                    evidence = {"error": f"Check timed out after {chk.timeout}s"}
                except Exception as ex:
                    status = "error"
                    evidence = {"error": str(ex)}


                exec_time_ms = round((time.perf_counter() - t_start) * 1000, 2)
                completed_checks_count += 1

                if status == "passed":
                    passed_checks_count += 1
                elif status == "warning":
                    warning_checks_count += 1
                else:
                    failed_checks_count += 1

                # Save Check Result
                chk_res = CheckResult(
                    assessment_id=assessment_id,
                    check_id=chk.check_id,
                    check_name=chk.name,
                    status=status,
                    execution_time_ms=exec_time_ms,
                    details=f"Completed in {exec_time_ms}ms with status {status}",
                    evidence_json=json.dumps(evidence)
                )
                db.add(chk_res)

                # Save Findings
                for f_data in findings_list:
                    all_findings.append(f_data)
                    new_finding = Finding(
                        assessment_id=assessment_id,
                        check_id=f_data["check_id"],
                        title=f_data["title"],
                        description=f_data["description"],
                        severity=f_data["severity"],
                        confidence=f_data["confidence"],
                        impact=f_data["impact"],
                        likelihood=f_data["likelihood"],
                        affected_component=f_data["affected_component"],
                        remediation=f_data["remediation"],
                        verification_steps=f_data.get("verification_steps", ""),
                        references_json=json.dumps(f_data.get("references", [])),
                        raw_evidence=f_data.get("raw_evidence", "")
                    )
                    db.add(new_finding)

                db.commit()

                progress_pct = int(25 + (completed_checks_count / len(plan.checks)) * 45)
                await broadcast_event(assessment_id, "check_completed", {
                    "check_id": chk.check_id,
                    "name": chk.name,
                    "status": status,
                    "execution_time_ms": exec_time_ms,
                    "findings_count": len(findings_list),
                    "progress_percent": progress_pct,
                    "completed": completed_checks_count,
                    "total": len(plan.checks)
                })

        # Run independent checks concurrently
        independent_checks = [c for c in plan.checks if not c.is_context_dependent]
        dependent_checks = [c for c in plan.checks if c.is_context_dependent]

        await asyncio.gather(*[run_single_check(c) for c in independent_checks])

        if not cancel_evt.is_set():
            for c in dependent_checks:
                await run_single_check(c)

        if cancel_evt.is_set():
            assessment.status = "cancelled"
            assessment.end_time = datetime.utcnow()
            db.commit()
            await broadcast_event(assessment_id, "stage_change", {"stage": "Cancelled", "message": "Assessment was cancelled by user."})
            return

        # 4. Stage: Risk Scoring & AI Analysis
        assessment.status = "analyzing"
        db.commit()
        await broadcast_event(assessment_id, "stage_change", {
            "stage": "Correlating findings and calculating risk",
            "progress_percent": 80,
            "message": "Synthesizing evidence, calculating deterministic posture score, and generating AI risk narrative..."
        })

        scoring = calculate_posture_score(all_findings)
        assessment.posture_score = scoring.posture_score
        assessment.score_rating = scoring.score_rating
        assessment.passed_checks = passed_checks_count
        assessment.warning_checks = warning_checks_count
        assessment.failed_checks = failed_checks_count
        assessment.critical_findings_count = scoring.critical_count
        assessment.high_findings_count = scoring.high_count
        assessment.medium_findings_count = scoring.medium_count
        assessment.low_findings_count = scoring.low_count
        assessment.info_findings_count = scoring.info_count
        db.commit()

        # AI Analysis
        ai_res = await analyze_assessment_findings(
            hostname=hostname,
            findings=all_findings,
            posture_score=scoring.posture_score,
            score_rating=scoring.score_rating
        )

        assessment.ai_summary = ai_res.executive_summary
        assessment.business_impact = ai_res.business_impact
        assessment.remediation_summary = ai_res.correlated_findings_overview
        assessment.executive_roadmap = json.dumps(ai_res.remediation_roadmap)

        # 5. Stage: Completed
        elapsed_total = round(time.perf_counter() - start_time_perf, 2)
        assessment.duration_seconds = elapsed_total
        assessment.end_time = datetime.utcnow()
        assessment.status = "completed_with_errors" if failed_checks_count > 0 else "completed"
        db.commit()

        # Log audit entry
        audit = AuditLog(
            assessment_id=assessment_id,
            event_type="ASSESSMENT_COMPLETED",
            message=f"Assessment finished in {elapsed_total}s with score {scoring.posture_score}/100. Total findings: {len(all_findings)}"
        )
        db.add(audit)
        db.commit()

        await broadcast_event(assessment_id, "completed", {
            "status": assessment.status,
            "posture_score": scoring.posture_score,
            "score_rating": scoring.score_rating,
            "duration_seconds": elapsed_total,
            "total_findings": len(all_findings),
            "critical": scoring.critical_count,
            "high": scoring.high_count,
            "medium": scoring.medium_count,
            "low": scoring.low_count,
            "info": scoring.info_count
        })

    except Exception as e:
        assessment.status = "failed"
        assessment.error_message = str(e)
        assessment.end_time = datetime.utcnow()
        db.commit()
        await broadcast_event(assessment_id, "error", {"error": str(e)})
    finally:
        if assessment_id in cancellation_flags:
            del cancellation_flags[assessment_id]
        db.close()
