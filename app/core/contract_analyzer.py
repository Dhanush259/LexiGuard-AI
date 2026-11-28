import re
from typing import List, Dict, Any, Optional

class ContractAnalyzer:
    """
    Intelligent Legal Document & Contract Risk Analyzer.
    Segments agreements into distinct clauses, evaluates legal exposure,
    computes an overall Risk Index, and generates prescriptive mitigation redlines.
    """

    CATEGORIES = {
        "INDEMNIFICATION": ["indemnify", "indemnification", "hold harmless", "defend and hold"],
        "LIMITATION_OF_LIABILITY": ["limitation of liability", "liability cap", "consequential damages", "aggregate liability", "in no event shall"],
        "NON_COMPETE": ["non-compete", "covenant not to compete", "restraint of trade", "non-solicit", "solicitation"],
        "INTELLECTUAL_PROPERTY": ["intellectual property", "work for hire", "work made for hire", "all rights, title", "assigns", "patent", "copyright"],
        "TERMINATION": ["termination", "terminate", "term and termination", "for convenience", "cure period", "default"],
        "CONFIDENTIALITY": ["confidential", "confidentiality", "proprietary information", "non-disclosure", "trade secrets"],
        "GOVERNING_LAW": ["governing law", "jurisdiction", "venue", "arbitration", "courts of", "forum"],
        "DATA_PRIVACY": ["gdpr", "personal data", "data breach", "privacy policy", "security incident"],
        "WARRANTY": ["warranty", "warranties", "as is", "merchantability", "fitness for a particular purpose"],
        "FORCE_MAJEURE": ["force majeure", "act of god", "unforeseen events", "epidemic", "pandemic"]
    }

    def segment_clauses(self, raw_text: str) -> List[Dict[str, Any]]:
        """Segments raw contract text into structured clauses."""
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        if not lines:
            return []

        clauses = []
        current_title = "Preamble & Background"
        current_lines = []

        header_pattern = re.compile(
            r'^(?:(?:SECTION|ARTICLE|CLAUSE)\s+[\dIVXLCDM]+[:.]?|[\d]{1,2}\.[\d]?|[A-Z\s]{4,35}(?::|$))',
            re.IGNORECASE
        )

        for line in lines:
            # Check if this line looks like a new section heading
            is_header = bool(header_pattern.match(line)) and len(line) < 80
            if is_header and current_lines:
                clauses.append({
                    "title": current_title,
                    "text": " ".join(current_lines)
                })
                current_title = line
                current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            clauses.append({
                "title": current_title,
                "text": " ".join(current_lines)
            })

        return clauses

    def classify_clause(self, text: str) -> str:
        """Classify clause text into standard legal categories."""
        lower_text = text.lower()
        for cat, keywords in self.CATEGORIES.items():
            if any(kw in lower_text for kw in keywords):
                return cat
        return "GENERAL_PROVISION"

    def evaluate_clause_risk(self, category: str, text: str) -> Dict[str, Any]:
        """
        Evaluates risk score (0-100), risk level (LOW/MEDIUM/HIGH),
        danger flags, critique, and prescriptive redline advice.
        """
        lower = text.lower()
        risk_score = 15  # baseline
        flags = []
        critique = "Standard boilerplate provisions observed."
        recommendation = "Maintain standard terms with mutual reciprocity."
        redline = None

        if category == "INDEMNIFICATION":
            if any(term in lower for term in ["any and all", "unlimited", "regardless of negligence", "directly or indirectly"]):
                risk_score = 92
                flags.append("Unilateral uncapped indemnity")
                flags.append("Indemnity extends to other party's contributory fault")
                critique = "Critically high financial exposure: clause requires unconditional indemnity without fault-based limitations or monetary caps."
                recommendation = "Limit indemnification exclusively to third-party claims directly caused by proven gross negligence, intentional misconduct, or material breach."
                redline = "Each Party agrees to defend and indemnify the other Party from and against direct third-party claims, liabilities, and damages solely arising out of the indemnifying Party's gross negligence, willful misconduct, or material breach of this Agreement, subject to the Limitation of Liability section herein."

            elif "indemnify" in lower:
                risk_score = 55
                flags.append("Standard indemnity clause without express mutual protection")
                critique = "Clause requires scrutiny to guarantee indemnity is bilateral and includes right to control legal defense."
                recommendation = "Add reciprocal obligations and defense approval rights."

        elif category == "LIMITATION_OF_LIABILITY":
            if any(term in lower for term in ["$50", "$100", "negligible", "client's total aggregate liability shall under no circumstances exceed"]) and "unlimited" in lower:
                risk_score = 95
                flags.append("Grossly asymmetric liability cap")
                flags.append("Exclusion of all client liability with unlimited vendor liability")
                critique = "Severely one-sided clause: provides negligible protection ($50) for one party while leaving the other party exposed to unlimited liability."
                recommendation = "Establish a balanced, mutual liability cap tied to fees paid over the preceding 12 months."
                redline = "EXCEPT FOR BREACHES OF CONFIDENTIALITY OR INDEMNIFICATION OBLIGATIONS, NEITHER PARTY SHALL BE LIABLE FOR INDIRECT, SPECIAL, OR CONSEQUENTIAL DAMAGES. EACH PARTY'S TOTAL AGGREGATE LIABILITY SHALL BE CAPPED AT THE TOTAL FEES PAID OR PAYABLE DURING THE TWELVE (12) MONTHS PRECEDING THE CLAIM."

            elif "limitation of liability" in lower or "aggregate liability" in lower:
                risk_score = 40
                critique = "Liability cap present; verify carve-outs for IP infringement, confidentiality, and gross negligence."
                recommendation = "Ensure appropriate reciprocal carve-outs."

        elif category == "NON_COMPETE":
            if any(term in lower for term in ["36 months", "24 months", "anywhere in the world", "worldwide", "restraint"]):
                risk_score = 88
                flags.append("Excessive restrictive covenant duration (> 12 months)")
                flags.append("Unbounded worldwide geographical scope")
                critique = "Likely legally void or unenforceable under FTC non-compete rules and state restraint of trade statutes."
                recommendation = "Narrow duration to maximum 6-12 months and restrict geographic scope to specific territories where direct competition exists."
                redline = "During the term of this Agreement and for a period of six (6) months thereafter, the Party shall not directly solicit the existing active clients of the other Party with whom it directly interacted during the engagement."

            else:
                risk_score = 50
                flags.append("Standard non-solicitation or restrictive provision")
                critique = "Review territorial scope and customer reach."

        elif category == "INTELLECTUAL_PROPERTY":
            if any(term in lower for term in ["all rights", "at any time in its corporate history", "before, during, or after", "background ip"]):
                risk_score = 90
                flags.append("Broad overreach capturing background IP and pre-existing inventions")
                critique = "Expropriation hazard: attempts to capture proprietary intellectual property created prior to or outside the scope of this project."
                recommendation = "Expressly carve out background and pre-existing IP, assigning solely custom deliverables created specifically under this contract."
                redline = "Client shall own all rights, title, and interest in custom Deliverables created specifically for Client. Vendor retains all ownership of its pre-existing background IP, developer tools, and generic frameworks, granting Client a non-exclusive license to use such background IP solely as embedded in the Deliverables."

            else:
                risk_score = 30
                critique = "Standard IP allocation provision."

        elif category == "TERMINATION":
            if any(term in lower for term in ["immediately upon verbal", "without incurring any liability", "no right to terminate prior to 5 years"]):
                risk_score = 85
                flags.append("Unilateral termination for convenience without notice or cure period")
                flags.append("Asymmetric 5-year lock-in period")
                critique = "Highly inequitable: grants one party unrestricted immediate exit without payment for work in progress while locking the counterparty in."
                recommendation = "Require 30-60 days written notice, payment for completed milestones, and mutual rights of termination."
                redline = "Either Party may terminate this Agreement without cause upon sixty (60) days' prior written notice. In such event, Client shall promptly pay Vendor for all verified services performed up to the effective termination date. Either Party may terminate immediately for cause if a material breach remains uncured thirty (30) days following written notice."

            else:
                risk_score = 25
                critique = "Standard termination procedure."

        elif category == "GOVERNING_LAW":
            if any(term in lower for term in ["cayman islands", "bermuda", "distant jurisdiction", "exclusive personal jurisdiction"]):
                risk_score = 75
                flags.append("Remote offshore jurisdiction imposing prohibitive dispute costs")
                critique = "Remote jurisdiction creates procedural hurdle and significant litigation costs."
                recommendation = "Select mutual domestic jurisdiction or standardized neutral arbitration (e.g. AAA or JAMS)."
                redline = "This Agreement shall be governed by the laws of the State where the principal office of the defending party is situated, or resolved through mutual binding arbitration administered by the American Arbitration Association (AAA)."

            else:
                risk_score = 20
                critique = "Standard governing law clause."

        elif category == "CONFIDENTIALITY":
            if "in perpetuity" in lower or "indefinitely" in lower:
                risk_score = 60
                flags.append("Perpetual confidentiality without trade secret qualification")
                critique = "Perpetual non-disclosure for ordinary commercial data is burdensome and often unreasonable."
                recommendation = "Limit standard commercial disclosures to 2-3 years, with perpetual survival restricted strictly to trade secrets."
            else:
                risk_score = 15

        # Determine Risk Level Category
        if risk_score >= 70:
            level = "HIGH"
        elif risk_score >= 40:
            level = "MEDIUM"
        else:
            level = "LOW"

        return {
            "risk_score": risk_score,
            "risk_level": level,
            "danger_flags": flags,
            "critique": critique,
            "recommendation": recommendation,
            "redline_proposal": redline
        }

    def analyze_contract(self, text: str) -> Dict[str, Any]:
        """Executes full contract parsing, clause evaluation, and aggregate risk scoring."""
        clauses = self.segment_clauses(text)
        if not clauses:
            return {
                "overall_risk_score": 0,
                "overall_risk_level": "UNKNOWN",
                "summary": "No readable contract text found.",
                "total_clauses": 0,
                "high_risk_count": 0,
                "medium_risk_count": 0,
                "low_risk_count": 0,
                "clauses": []
            }

        analyzed_clauses = []
        high_count = 0
        med_count = 0
        low_count = 0
        total_weighted_score = 0.0

        for idx, clause in enumerate(clauses, 1):
            category = self.classify_clause(clause["title"] + " " + clause["text"])
            eval_result = self.evaluate_clause_risk(category, clause["text"])

            if eval_result["risk_level"] == "HIGH":
                high_count += 1
                total_weighted_score += eval_result["risk_score"] * 1.5
            elif eval_result["risk_level"] == "MEDIUM":
                med_count += 1
                total_weighted_score += eval_result["risk_score"] * 1.0
            else:
                low_count += 1
                total_weighted_score += eval_result["risk_score"] * 0.5

            analyzed_clauses.append({
                "clause_id": f"CLAUSE-{idx:02d}",
                "title": clause["title"],
                "category": category,
                "text": clause["text"],
                **eval_result
            })

        # Calculate normalized overall risk score (0-100)
        norm_denominator = (high_count * 1.5) + (med_count * 1.0) + (low_count * 0.5) or 1.0
        average_score = total_weighted_score / norm_denominator
        peak_score = max(c["risk_score"] for c in analyzed_clauses)
        # A single severe clause should not be diluted away by boilerplate.
        overall_score = min(100, int(max(average_score, 0.6 * peak_score + 0.4 * average_score)))

        # Adjust score if multiple high-risk flags exist
        if high_count >= 2:
            overall_score = max(overall_score, 78)

        if overall_score >= 70:
            overall_level = "HIGH RISK"
            summary_statement = "CRITICAL LEGAL EXPOSURE: Multiple predatory, unilateral, or unconscionable clauses detected. Significant revisions or legal counsel intervention strongly advised prior to execution."
        elif overall_score >= 40:
            overall_level = "MODERATE RISK"
            summary_statement = "MODERATE RISK IDENTIFIED: Agreement contains commercial terms that warrant negotiation, mutualization, and standard risk carve-outs."
        else:
            overall_level = "LOW RISK"
            summary_statement = "ACCEPTABLE RISK PROFILE: Terms appear largely standard and balanced with conventional legal protections."

        return {
            "overall_risk_score": overall_score,
            "overall_risk_level": overall_level,
            "summary": summary_statement,
            "total_clauses": len(analyzed_clauses),
            "high_risk_count": high_count,
            "medium_risk_count": med_count,
            "low_risk_count": low_count,
            "clauses": analyzed_clauses
        }

# Singleton instance
contract_analyzer = ContractAnalyzer()
