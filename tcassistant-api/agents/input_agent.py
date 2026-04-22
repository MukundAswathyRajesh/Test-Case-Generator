from typing import Dict, Any


class InputAgent:
    """
    Handles:
    1. Normalizing raw payload from frontend
    2. Validating critical inputs
    3. Preparing prompt variables
    4. Injecting variables into the master prompt
    """

    def normalize(self, payload: Dict[str, Any]) -> Dict[str, str]:
        jira = payload.get("jira") or {}
        metadata = payload.get("metadata") or {}

        normalized = {
            "feature_name": self._clean(payload.get("feature_name")),
            "feature_type": self._clean(payload.get("feature_type")),
            "feature_description": self._clean(payload.get("feature_description")),
            "user_type": self._clean(payload.get("user_type")),
            "platform": self._clean(payload.get("platform")),
            "device_state": self._clean(payload.get("device_state")),
            "deployment_type": self._clean(payload.get("deployment_type")),
            "scenario": self._clean(payload.get("scenario")),
            "additional_context": self._clean(payload.get("additional_context")),
            "jira_url": self._clean(jira.get("ticket_url")),
            "updates": self._clean(jira.get("updates")),
            "test_data": self._clean(payload.get("test_data")),
            "output_mode": self._clean(payload.get("output_mode")) or "ADO",
            "source": self._clean(metadata.get("source")) or "ui",
            "timestamp": self._clean(metadata.get("timestamp")),
        }

        normalized["output_mode"] = self._normalize_output_mode(normalized["output_mode"])
        normalized["user_type"] = self._normalize_user_type(normalized["user_type"])

        return normalized

    def validate(self, normalized: Dict[str, str]) -> Dict[str, Any]:
        """
        Returns a validation result instead of throwing immediately,
        so your API can decide how to respond.
        """
        errors = []

        if not normalized["feature_name"]:
            errors.append("Feature Name is required.")

        if not normalized["scenario"]:
            errors.append("Scenario is required.")

        return {
            "is_valid": len(errors) == 0,
            "errors": errors
        }

    def build_prompt_variables(self, normalized: Dict[str, str]) -> Dict[str, str]:
        """
        Creates the exact placeholder map expected by the master prompt.
        """
        return {
            "feature_name": normalized["feature_name"],
            "feature_type": normalized["feature_type"],
            "feature_description": normalized["feature_description"],
            "user_type": normalized["user_type"],
            "platform": normalized["platform"],
            "device_state": normalized["device_state"],
            "deployment_type": normalized["deployment_type"],
            "scenario": normalized["scenario"],
            "additional_context": normalized["additional_context"],
            "jira_url": normalized["jira_url"],
            "updates": normalized["updates"],
            "test_data": normalized["test_data"],
            "output_mode": normalized["output_mode"],
            "source": normalized["source"],
            "timestamp": normalized["timestamp"],
        }

    def build_prompt(self, master_prompt: str, normalized: Dict[str, str]) -> str:
        """
        Injects normalized values into the prompt placeholders.
        """
        variables = self.build_prompt_variables(normalized)

        return master_prompt.format(
            feature_name=variables["feature_name"],
            feature_type=variables["feature_type"],
            feature_description=variables["feature_description"],
            user_type=variables["user_type"],
            platform=variables["platform"],
            device_state=variables["device_state"],
            deployment_type=variables["deployment_type"],
            scenario=variables["scenario"],
            additional_context=variables["additional_context"],
            jira_url=variables["jira_url"],
            updates=variables["updates"],
            test_data=variables["test_data"],
            output_mode=variables["output_mode"],
            source=variables["source"],
            timestamp=variables["timestamp"],
        )

    def process(self, payload: Dict[str, Any], master_prompt: str) -> Dict[str, Any]:
        """
        One-step helper for endpoint usage.
        """
        normalized = self.normalize(payload)
        validation = self.validate(normalized)

        if not validation["is_valid"]:
            return {
                "status": "error",
                "message": "Insufficient input to generate test cases",
                "errors": validation["errors"],
                "normalized_input": normalized
            }

        final_prompt = self.build_prompt(master_prompt, normalized)

        return {
            "status": "success",
            "normalized_input": normalized,
            "final_prompt": final_prompt
        }

    def _clean(self, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    def _normalize_output_mode(self, value: str) -> str:
        normalized = value.upper().strip()
        if normalized not in {"ADO", "CSV"}:
            return "ADO"
        return normalized

    def _normalize_user_type(self, value: str) -> str:
        raw = value.strip().lower()

        mapping = {
            "admin": "Admin",
            "it admin": "IT Admin",
            "itadmin": "IT Admin",
            "end user": "End User",
            "enduser": "End User",
            "system": "System"
        }

        return mapping.get(raw, value.strip())