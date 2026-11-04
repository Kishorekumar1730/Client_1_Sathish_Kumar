import datetime
import json
import os
import sys
import time

# Add backend directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.models import Scheme
from app.services.link_verifier import probe_url


def run_audit():
    db = SessionLocal()
    try:
        schemes = db.query(Scheme).order_by(Scheme.id).all()
        print(f"Starting comprehensive link audit for {len(schemes)} schemes in PostgreSQL...\n")

        audit_records = []
        now = datetime.datetime.now(datetime.UTC)

        verified_count = 0
        info_only_count = 0
        redirected_count = 0
        broken_count = 0
        unverified_count = 0

        for idx, s in enumerate(schemes, 1):
            print(f"[{idx}/{len(schemes)}] Auditing: {s.title} ({s.type})")

            # Identify information URL
            info_url = s.official_information_url or s.source_url or s.official_url
            info_res = probe_url(info_url, timeout=12)

            # Identify application URL
            app_url = s.official_application_url
            app_res = probe_url(app_url, timeout=12) if app_url else None

            # Determine status
            notes = []
            final_redirect = None

            info_ok = info_res["status"] in ("verified", "redirected")
            app_ok = app_res is not None and app_res["status"] in ("verified", "redirected")

            if info_res.get("redirected") and info_res.get("final_url"):
                notes.append(f"Info URL redirected: {info_res['final_url']}")
                final_redirect = info_res.get("final_url")
            if info_res.get("ssl_warning"):
                notes.append("Info portal uses government CA certificate")
            if info_res.get("error"):
                notes.append(f"Info note: {info_res['error']}")

            if app_res:
                if app_res.get("redirected") and app_res.get("final_url"):
                    notes.append(f"App URL redirected: {app_res['final_url']}")
                    final_redirect = app_res.get("final_url")
                if app_res.get("ssl_warning"):
                    notes.append("App portal uses government CA certificate")
                if app_res.get("error"):
                    notes.append(f"App note: {app_res['error']}")
            else:
                notes.append("No online portal; citizen applies offline/in-person at designated government department/CSC.")

            # Classification & safe publication rules
            if info_ok and app_ok:
                status = "verified"
                s.is_direct_apply = True
                s.official_url = app_res.get("final_url") or app_url
                verified_count += 1
            elif info_ok and not app_url:
                status = "info_only"
                s.is_direct_apply = False
                s.official_url = info_res.get("final_url") or info_url
                info_only_count += 1
            elif info_ok and app_url and not app_ok:
                status = "info_only"
                s.is_direct_apply = False # Safely disable broken/unverified application button
                s.official_url = info_res.get("final_url") or info_url
                notes.append("Direct online application link disabled pending portal recovery.")
                info_only_count += 1
            elif info_res["status"] == "redirected":
                status = "redirected"
                s.official_url = info_res.get("final_url") or info_url
                redirected_count += 1
            elif info_res["status"] == "broken":
                status = "broken"
                s.is_direct_apply = False
                broken_count += 1
            else:
                status = "unverified"
                s.is_direct_apply = False
                unverified_count += 1

            s.link_status = status
            s.last_checked_at = now
            s.last_verified_at = now if info_ok else s.last_verified_at
            s.final_redirect_url = final_redirect
            s.verification_notes = " | ".join(notes)

            audit_record = {
                "id": s.id,
                "title": s.title,
                "type": s.type,
                "department": s.department,
                "category": s.category,
                "info_url": info_url,
                "info_status": info_res["status"],
                "info_http_code": info_res["http_status"],
                "info_final_url": info_res["final_url"],
                "app_url": app_url,
                "app_status": app_res["status"] if app_res else "none",
                "app_http_code": app_res["http_status"] if app_res else None,
                "app_final_url": app_res["final_url"] if app_res else None,
                "final_link_status": status,
                "is_direct_apply": s.is_direct_apply,
                "published_official_url": s.official_url,
                "ssl_warning": info_res.get("ssl_warning") or (app_res.get("ssl_warning") if app_res else False),
                "verification_notes": s.verification_notes,
                "last_checked_at": now.isoformat()
            }
            audit_records.append(audit_record)

            print(f"   -> Status: {status} | Direct Apply: {s.is_direct_apply} | Info HTTP: {info_res['http_status']}")
            time.sleep(0.3)

        db.commit()
        print("\nAll scheme records updated and committed to PostgreSQL.\n")

        # Save audit results to JSON
        audit_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit_results.json")
        with open(audit_file_path, "w", encoding="utf-8") as f:
            json.dump(audit_records, f, indent=2)

        print("Audit report written to scripts/audit_results.json")
        print("\n============= AUDIT METRICS SUMMARY =============")
        print(f"Total Scheme & Loan Records: {len(schemes)}")
        print(f"Verified (Info + Online App Verified): {verified_count}")
        print(f"Info Only (Verified Info, Offline/CSC App): {info_only_count}")
        print(f"Redirected and Confirmed: {redirected_count}")
        print(f"Broken: {broken_count}")
        print(f"Unverified / Pending Manual Review: {unverified_count}")
        print(f"Active Direct Apply Links Published: {sum(1 for s in audit_records if s['is_direct_apply'])}")
        print("=================================================\n")

    except Exception as e:
        db.rollback()
        print(f"Audit failed with error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    run_audit()
