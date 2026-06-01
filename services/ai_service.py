class AIService:
    def summarize_operation(self, action: str, payload: dict, result: dict) -> str:
        return f"Operation {action} executed with payload {payload} and result {result}."
