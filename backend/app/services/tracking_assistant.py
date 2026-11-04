"""Evidence-Grounded AI Tracking Assistant for GovSchemes Application Lifecycle.

Complies strictly with Module 5 & Module 7 of the Requirements Specification:
- Answers citizen inquiries based strictly on recorded application state, verified scheme guidelines, and official timelines.
- Never predicts approval/rejection as fact or guarantees funding.
- Never invents reference numbers or claims external contact without proof.
- Distinguishes USER_CONFIRMED from OFFICIAL_API_VERIFIED evidence.
"""

import os
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger
from app.db.models import TrackedApplication

logger = get_logger(__name__)


class TrackingAssistantService:
    """AI Assistant that provides grounded explanations, timeline summaries, and next-step advice."""

    @staticmethod
    def answer_query(
        application: TrackedApplication,
        citizen_query: str,
    ) -> dict[str, Any]:
        """Generate evidence-grounded answer for citizen regarding application status."""
        scheme = application.scheme
        events = application.timeline_events or []
        reminders = application.reminders or []

        # 1. Compile verified application context
        timeline_summary = []
        for ev in reversed(events[:5]):
            t_str = ev.event_timestamp.strftime("%d %b %Y %H:%M UTC") if ev.event_timestamp else "N/A"
            timeline_summary.append(f"- [{t_str}] {ev.event_type}: {ev.notes or 'No details'} (Level: {ev.verification_level})")

        pending_reminders = []
        for rem in reminders:
            if not rem.is_completed:
                due_str = rem.due_date.strftime("%d %b %Y") if rem.due_date else "N/A"
                pending_reminders.append(f"- {rem.title} (Due: {due_str})")

        context_summary = (
            f"Scheme/Loan: {scheme.title} (Type: {scheme.type.upper()})\n"
            f"Nodal Department/Authority: {scheme.department or 'Government Authority'}\n"
            f"Current Status: {application.status} ({application.verification_level})\n"
            f"Application Reference Number: {application.external_reference_number or 'Not yet recorded'}\n"
            f"User Submission Date: {application.user_reported_submission_date or 'Not reported'}\n"
            f"Official Application URL: {scheme.official_application_url or scheme.official_url or 'N/A'}\n"
            f"Recent Timeline Events:\n" + ("\n".join(timeline_summary) if timeline_summary else "No events yet recorded.") + "\n"
            "Pending Actions/Reminders:\n" + ("\n".join(pending_reminders) if pending_reminders else "No pending reminders.")
        )

        verification_advisory = (
            "Current status is verified by: " + (
                "Official Sovereign Integration" if application.verification_level.startswith("OFFICIAL")
                else "Citizen Self-Report (Awaiting independent departmental verification)"
            )
        )

        evidence_sources = [
            f"Official Scheme Record #{scheme.id}: {scheme.title}",
            scheme.official_application_url or scheme.official_url or "https://www.myscheme.gov.in",
        ]
        if application.external_reference_number:
            evidence_sources.append(f"Recorded Application ID: {application.external_reference_number}")

        # 2. Heuristic and Fallback Response Assembly
        q_lower = citizen_query.lower()
        suggested_next_steps = []

        if "status" in q_lower or "what is" in q_lower or "where" in q_lower:
            answer_text = (
                f"Your application for '{scheme.title}' is currently marked as **{application.status}** "
                f"with verification level **{application.verification_level}**.\n\n"
            )
            if application.status == "NOT_STARTED":
                answer_text += (
                    "You have initiated tracking, but have not yet submitted on the official portal. "
                    "Use the 'Open Official Portal' button to proceed with the online application."
                )
                suggested_next_steps.append("Open official government portal to begin form submission.")
            elif application.status == "APPLICATION_IN_PROGRESS":
                answer_text += (
                    "You have opened the official portal. Once you complete the online submission, please enter your "
                    "Application Reference Number and submission date here to maintain your audit record."
                )
                suggested_next_steps.append("Obtain application acknowledgment receipt from the official portal.")
                suggested_next_steps.append("Enter your reference number in GovSchemes tracking.")
            elif application.status == "SUBMITTED":
                answer_text += (
                    "Your application is recorded as submitted. Official scrutiny by the department usually takes 2–4 weeks. "
                    "We recommend checking the official portal periodically for any query letters or document notices."
                )
                suggested_next_steps.append("Set a reminder for status check in 14 days.")
            elif application.status in ("ADDITIONAL_INFORMATION_REQUIRED", "DOCUMENTS_PENDING"):
                answer_text += (
                    "Your application requires attention. Please check your official portal login or registered SMS/email "
                    "for specific queries raised by the scrutiny officer."
                )
                suggested_next_steps.append("Log into official portal to submit required clarification.")
            elif application.status == "APPROVED":
                answer_text += (
                    "Your application has reached the Approved stage. Nodal bank or treasury disbursement will follow "
                    "via Direct Benefit Transfer (DBT) into your Aadhaar-seeded bank account."
                )
                suggested_next_steps.append("Verify Aadhaar seeding on NPCI portal for bank credit.")
            else:
                answer_text += f"Next action scheduled: {application.next_action or 'Monitor official communication.'}"

        elif "document" in q_lower or "proof" in q_lower or "paper" in q_lower:
            docs = scheme.required_documents or ["Aadhaar Card", "Bank Account Passbook", "Income / Caste Certificate"]
            doc_list_str = "\n".join([f"- {d}" for d in docs])
            answer_text = (
                f"For '{scheme.title}', the standard verified documents required by {scheme.department or 'the department'} include:\n"
                f"{doc_list_str}\n\n"
                "Ensure all copies are legible and self-attested before uploading on the official portal."
            )
            suggested_next_steps.append("Gather and scan all mandatory identity and financial proofs.")

        elif "deadline" in q_lower or "when" in q_lower or "time" in q_lower:
            deadline_str = application.next_action_deadline.strftime("%d %B %Y") if application.next_action_deadline else "No active deadline recorded."
            answer_text = (
                f"The next scheduled action deadline for your application is: **{deadline_str}**.\n\n"
                "Government welfare windows are subject to budgetary cycles. Always check official notifications for final cut-off dates."
            )
            suggested_next_steps.append("Schedule a calendar reminder for upcoming deadlines.")

        else:
            answer_text = (
                f"Regarding your inquiry about '{scheme.title}': Your application is currently recorded as **{application.status}**. "
                f"The department in charge is {scheme.department or 'the Government of India'}. "
                "You can update your status at any time, or click 'Open Official Portal' to review sovereign portal alerts."
            )
            suggested_next_steps.append("Review timeline events for full transaction history.")

        # 3. LLM Enhancement (if Google Gemini API is available)
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key and settings.ENVIRONMENT != "test":
            try:
                from google import genai

                client = genai.Client(api_key=api_key)
                prompt = (
                    "You are the GovSchemes Intelligent Application Tracking Assistant. "
                    "Answer the citizen's query based strictly on the verified application data below.\n"
                    "RULES:\n"
                    "1. Never invent statuses, approval odds, loan disbursal dates, or reference numbers.\n"
                    "2. Clearly distinguish USER_CONFIRMED from OFFICIAL_API_VERIFIED.\n"
                    "3. If details are missing, state so transparently and advise how to verify.\n"
                    "4. Be polite, concise, and professional.\n\n"
                    f"APPLICATION CONTEXT:\n{context_summary}\n\n"
                    f"CITIZEN QUESTION: {citizen_query}\n\n"
                    "Helpful Answer:"
                )
                response = client.models.generate_content(
                    model=settings.GEMINI_MODEL,
                    contents=prompt,
                )
                if response and response.text:
                    answer_text = response.text.strip()
            except Exception as e:
                logger.debug("Gemini dynamic query generation fallback to deterministic answer: %s", e)

        return {
            "answer": answer_text,
            "context_summary": context_summary,
            "evidence_sources": evidence_sources,
            "suggested_next_steps": suggested_next_steps,
            "verification_advisory": verification_advisory,
        }
